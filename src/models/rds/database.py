import logging
import typing
from contextlib import contextmanager
from contextvars import ContextVar
from copy import deepcopy
from datetime import datetime
from http import HTTPStatus
from uuid import uuid4

from fastapi import HTTPException, status
from more_itertools import flatten
from sqlalchemy import create_engine
from sqlalchemy import event
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.exc import DatabaseError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.declarative import as_declarative, DeclarativeMeta
from sqlalchemy.orm import Query, Session, scoped_session, sessionmaker
from sqlalchemy.orm.state import InstanceState
from sqlalchemy.sql.schema import MetaData
from sqlalchemy_searchable import SearchQueryMixin
from starlette.datastructures import MutableHeaders
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

from .utils import json_dumps, json_loads

forbidden_fields = ["created_at", "modified_at"]
T = typing.TypeVar("T", bound="SQLAlchemyModel")

class ProblemDetailException(HTTPException):
    def __init__(
            self,
            status_code: int,
            title: typing.Optional[str] = None,
            detail: typing.Any = None,
            headers: typing.Optional[dict] = None,
            error_type: typing.Optional[str] = None,
    ) -> None:
        if headers is None:
            headers = {}

        super().__init__(status_code=status_code, detail=detail, headers=headers)
        self.title = title
        self.type = error_type

def raise_status(
        status_code: int,
        detail: typing.Any = None,
        headers: typing.Optional[typing.Union[MutableHeaders, typing.Dict]] = None,
) -> typing.NoReturn:
    status_code = HTTPStatus(status_code)
    if isinstance(headers, MutableHeaders):
        headers = dict(**headers)
    raise ProblemDetailException(status_code=status_code.value, title=status_code.phrase, detail=detail, headers=headers)

class SearchQuery(Query, SearchQueryMixin):
    """Custom Query class to have search() property."""

    pass

class NoSessionError(RuntimeError):
    pass

class BaseModelMeta(DeclarativeMeta):
    """Using this metaclass means that we can set and access query as a property at a class level."""

    def set_query(self, query: SearchQuery) -> None:
        self._query = query

    @property
    def query(self) -> SearchQuery:
        if self._query is not None:
            return self._query
        else:
            raise NoSessionError("Cant get session. Please, call BaseModel.set_query() first")

@as_declarative(metaclass=BaseModelMeta)
class _Base:
    """SQLAlchemy base class."""

    __abstract__ = True

    _json_include: typing.List = []
    _json_exclude: typing.List = []

    def __json__(self, excluded_keys: typing.Set = ()) -> typing.Dict:  # noqa: B006
        ins = sa_inspect(self)

        columns = set(ins.mapper.column_attrs.keys())
        relationships = set(ins.mapper.relationships.keys())
        unloaded = ins.unloaded
        expired = ins.expired_attributes
        include = set(self._json_include)
        exclude = set(self._json_exclude) | set(excluded_keys)
        keys = columns | relationships
        if not ins.transient:
            keys -= unloaded
        if ins.expired:
            keys |= expired
        keys |= include
        if ins.deleted or ins.detached:
            keys -= relationships
            keys -= unloaded
        keys -= exclude

        return {key: getattr(self, key) for key in keys}


class BaseModel(_Base):
    """
    Separate BaseModel class to be able to include mixins and to Fix typing.
    This should be used instead of Base.
    """

    metadata: typing.ClassVar[MetaData]
    query: typing.ClassVar[SearchQuery]
    set_query: typing.ClassVar[typing.Callable[[SearchQuery], None]]

    __abstract__ = True

    __init__: typing.Callable[..., _Base]  # type: ignore

    def __repr__(self) -> str:
        inst_state: InstanceState = sa_inspect(self)
        attr_vals = [
            f"{attr.key}={getattr(self, attr.key)}"
            for attr in inst_state.mapper.column_attrs
            if attr.key not in ["tsv"]
        ]
        return f"{self.__class__.__name__}({', '.join(attr_vals)})"

    def dict(self):
        return {c.name: getattr(self, c.name, None) for c in self.__table__.columns}

    def list(self):
        return [getattr(self, c.name, None) for c in self.__table__.columns]

    @classmethod
    def _merge(cls: typing.Type[T], db_session: Session, db_obj: typing.Dict) -> None:
        obj = cls(**db_obj)
        try:
            db_session.merge(obj)
            db_session.commit()
        except DatabaseError as dbe:
            raise dbe
        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))
        except Exception as e:
            raise e

    @classmethod
    def save(cls: typing.Type[T], session: Session, db_obj) -> None:
        json_dict = transform_json(db_obj)
        cls._merge(session, json_dict)

    @classmethod
    def __check_exist_column(cls: typing.Type[T], session: Session, column, value):
        is_exist = session.query(cls).filter(cls.__dict__[column] == value).first()
        return True if is_exist else False

    @classmethod
    def create_or_update_on_key(cls: typing.Type[T], session: Session, db_obj, column, value) -> None:
        if not cls.__check_exist_column(session, column, value):
            cls.save(session, db_obj)
        else:
            cls.update_on_key(session, db_obj, column, value)

    @classmethod
    def update_on_key(cls: typing.Type[T], session: Session, base_model, on_key, by_value) -> None:
        json_dict = transform_json(base_model)
        instance = session.query(cls).filter(cls.__dict__[on_key] == by_value)
        try:
            instance.update(json_dict)
            session.commit()
        except DatabaseError as dbe:
            raise dbe
        except Exception as e:
            raise e

    @classmethod
    def create_or_update(cls: typing.Type[T], session: Session, data_object) -> None:
        json_dict = transform_json(data_object)
        pk = list(
            {k: v for k, v in cls.__table__.columns.items() if v.primary_key}.keys()
        )[0]
        instance = cls.query.filter(cls.__dict__[pk] == json_dict[pk])
        if not instance:
            cls.save(session, data_object)
        try:
            cls._merge(session, json_dict)
        except DatabaseError as dbe:
            raise dbe
        except Exception as e:
            raise e

    @classmethod
    def update(cls: typing.Type[T], session: Session, base_model) -> None:
        json_dict = transform_json(base_model)
        pk = list(
            {k: v for k, v in cls.__table__.columns.items() if v.primary_key}.keys()
        )[0]
        instance = cls.query.filter(cls.__dict__[pk] == json_dict[pk])
        if not instance:
            raise_status(HTTPStatus.NOT_FOUND)
        try:
            cls._merge(session, json_dict)
        except DatabaseError as dbe:
            raise dbe
        except Exception as e:
            raise e

    @classmethod
    def delete(cls: typing.Type[T], session: Session, primary_key) -> None:
        pk = list(
            {k: v for k, v in cls.__table__.columns.items() if v.primary_key}.keys()
        )[0]
        row_count = cls.query.filter(cls.__dict__[pk] == primary_key).delete()
        session.commit()
        if row_count > 0:
            return None

    @classmethod
    def _all_subclasses(cls):
        """ Get all subclasses of cls, descending. So, if A is a subclass of B is a subclass of cls, this
            will include A and B.
            (Does not include cls) """
        children = cls.__subclasses__()
        result = []
        while children:
            next = children.pop()
            subclasses = next.__subclasses__()
            result.append(next)
            for subclass in subclasses:
                children.append(subclass)
        return result

def transform_json(json_dict: typing.Dict) -> typing.Dict:
    def _contains_list(coll: typing.Iterable[typing.Any]) -> bool:
        return len(list(filter(lambda item: isinstance(item, list), coll))) > 0

    def _do_transform(items: typing.Iterable[typing.Tuple[str, typing.Any]]) -> typing.Dict:
        return dict(map(_parse, items))

    def _parse(item: typing.Tuple[str, typing.Any]) -> typing.Tuple[str, typing.Any]:
        return item

    cleanse_json(json_dict)

    if _contains_list(json_dict.values()):
        return _do_transform(json_dict.items())

    return json_dict


def cleanse_json(json_dict: typing.Dict) -> None:
    copy_json_dict = deepcopy(json_dict)
    for k in copy_json_dict.keys():
        if copy_json_dict[k] is None:
            del json_dict[k]
    for forbidden in forbidden_fields:
        if forbidden in json_dict:
            del json_dict[forbidden]
        rel: typing.Dict
        for rel in flatten(
                list(filter(lambda i: isinstance(i, list), json_dict.values()))
        ):
            cleanse_json(rel)

def update_created_modified_on_create_listener(mapper, connection, target):
    """ Event listener that runs before a record is updated, and sets the create/modified field accordingly."""
    # it's okay if one of these fields doesn't exist - SQLAlchemy will silently ignore it.
    target.created = datetime.utcnow()
    target.modified = datetime.utcnow()


def update_modified_on_update_listener(mapper, connection, target):
    """ Event listener that runs before a record is updated, and sets the modified field accordingly."""
    # it's okay if this field doesn't exist - SQLAlchemy will silently ignore it.
    target.modified = datetime.utcnow()


for cls in BaseModel._all_subclasses():
    event.listen(cls, 'before_insert', update_created_modified_on_create_listener)
    event.listen(cls, 'before_update', update_modified_on_update_listener)


class WrappedSession(Session):
    """This Session class allows us to disable commit during steps."""

    def commit(self) -> None:
        if self.info.get("disabled", False):
            self.info.get("logger", logging).warning(
                "Step function tried to issue a commit. It should not! "
                "Will execute commit on behalf of step function when it returns."
            )
        else:
            super().commit()

ENGINE_ARGUMENTS = {
    "connect_args": {"connect_timeout": 10, "options": "-c timezone=UTC"},
    "pool_pre_ping": True,
    "pool_size": 60,
    "json_serializer": json_dumps,
    "json_deserializer": json_loads,
}
SESSION_ARGUMENTS = {"class_": WrappedSession, "autocommit": False, "autoflush": True, "query_cls": SearchQuery}

class Database:
    """Setup and contain our database connection.
    This is used to be able to setup the database in an uniform way while allowing easy testing and session management.
    Session management is done using ``scoped_session`` with a special scopefunc, because we cannot use
    threading.local(). Contextvar does the right thing with respect to asyncio and behaves similar to threading.local().
    We only store a random string in the contextvar and let scoped session do the heavy lifting. This allows us to
    easily start a new session or get the existing one using the scoped_session mechanics.
    """

    def __init__(
            self, db_url: str
    ) -> None:
        self.request_context: ContextVar[str] = ContextVar("request_context", default="")
        self.engine = create_engine(db_url, **ENGINE_ARGUMENTS)
        self.session_factory = sessionmaker(bind=self.engine, **SESSION_ARGUMENTS)

        self.scoped_session = scoped_session(self.session_factory, self._scopefunc)
        BaseModel.set_query(typing.cast(SearchQuery, self.scoped_session.query_property()))

    def _scopefunc(self) -> typing.Optional[str]:
        scope_str = self.request_context.get()
        return scope_str

    @property
    def session(self) -> WrappedSession:
        return self.scoped_session()

    @contextmanager
    def database_scope(self, **kwargs: typing.Any) -> typing.Generator["Database", None, None]:
        """Create a new database session (scope).
        This creates a new database session to handle all the database connection from a single scope (request or workflow).
        This method should typically only been called in request middleware or at the start of workflows.
        Args:
            ``**kwargs``: Optional session kw args for this session
        """
        token = self.request_context.set(str(uuid4()))
        self.scoped_session(**kwargs)
        yield self
        self.scoped_session.remove()
        self.request_context.reset(token)

class DBSessionMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp, database: Database, commit_on_exit: bool = False):
        super().__init__(app)
        self.commit_on_exit = commit_on_exit
        self.database = database

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        with self.database.database_scope():
            response = await call_next(request)
        return response

@contextmanager
def disable_commit(db: Database) -> typing.Iterator:
    restore = True
    # If `db.session` already has its `commit` method disabled we won't try disabling *and* restoring it again.
    if db.session.info.get("disabled", False):
        restore = False
    else:
        logging.debug("Temporarily disabling commit.")
        db.session.info["disabled"] = True
    try:
        yield
    finally:
        if restore:
            logging.debug("Reenabling commit.")
            db.session.info["disabled"] = False
            db.session.info["logger"] = None

@contextmanager
def transactional(db: Database) -> typing.Iterator:
    """Run a step function in an implicit transaction with automatic rollback or commit.
    It will rollback in case of error, commit otherwise. It will also disable the `commit()` method
    on `BaseModel.session` for the time `transactional` is in effect.
    """
    try:
        with disable_commit(db):
            yield
        logging.debug("Committing transaction.")
        db.session.commit()
    except Exception:
        logging.warning("Rolling back transaction.")
        raise
    finally:
        # Extra safe guard rollback. If the commit failed there is still a failed transaction open.
        # BTW: without a transaction in progress this method is a pass-through.
        db.session.rollback()