import os
from enum import Enum
import string
from datetime import datetime
from math import ceil
from random import getrandbits, choices
from typing import TypeVar, Type, Dict
import inspect
from typing import Any, Type
from fastapi import Request
from fastapi import Form, Depends

from pydantic import BaseModel
try:
    from pydantic.v1.fields import ModelField
except ImportError:
    from pydantic.fields import ModelField
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel

ModelType = TypeVar("ModelType", bound=BaseModel)

class Environment(Enum):
    development = 'development'
    staging = 'staging'
    stable = 'production'

    def __str__(self):
        return self.name

    def is_stable(self):
        return self is Environment.stable


def env(name, default=None):
    return os.environ.get(name, default)

async def convert_body_to_dict(cls: Type[ModelType], body_form: Request) -> Dict:
    data = cls(**await body_form.form())
    crm_data = jsonable_encoder(data)
    return crm_data


def id_generator(prefix: str):
    return prefix + "".join(choices(string.ascii_uppercase + string.digits, k=9))


def gen_subcriber_id() -> str:
    _PREFIX = "DIRECT-"
    _bytes = (hex(ceil(datetime.utcnow().timestamp() * 1000))[2:] + hex(getrandbits(96))[2:])[:32]
    return f"{_PREFIX}{_bytes[:8]}-{_bytes[8:12]}-4{_bytes[13:16]}-{_bytes[16:19]}9-{_bytes[20:32]}"


def pascalize(s: str) -> str:
    words = s.split("_")
    return "".join(word.capitalize() for word in words)


def as_form(cls: Type[BaseModel]) -> Type[BaseModel]:
    """
    Adds an `as_form` class method to decorated models. The `as_form` class
    method can be used with `FastAPI` endpoints.

    Args:
        cls: The model class to decorate.

    Returns:
        The decorated class.

    """

    def make_form_parameter(field: ModelField) -> Any:
        """
        Converts a field from a `Pydantic` model to the appropriate `FastAPI`
        parameter type.

        Args:
            field: The field to convert.

        Returns:
            Either the result of `Form`, if the field is not a sub-model, or
            the result of `Depends` if it is.

        """
        if issubclass(field.type_, BaseModel):
            # This is a sub-model.
            assert hasattr(field.type_, "as_form"), (
                f"Sub-model class for {field.name} field must be decorated with"
                f" `as_form` too."
            )
            return Depends(field.type_.as_form)
        else:
            return Form(field.default) if not field.required else Form(...)

    new_params = [
        inspect.Parameter(
            field.alias,
            inspect.Parameter.POSITIONAL_ONLY,
            default=make_form_parameter(field),
        )
        for field in cls.__fields__.values()
    ]

    async def _as_form(**data):
        return cls(**data)

    sig = inspect.signature(_as_form)
    sig = sig.replace(parameters=new_params)
    _as_form.__signature__ = sig
    setattr(cls, "as_form", _as_form)
    return cls


def hidden_email(email):
    if not email:
        return ''
    if '@' not in email:
        return '***'

    email_obj = email.split('@')
    if len(email_obj) == 2:
        name_part = email_obj[0]
        domain_part = email_obj[1]
        if len(name_part) > 6:
            return f'{name_part[:3]}***{name_part[-3:]}@{domain_part}'
        elif len(name_part) > 4:
            return f'{name_part[0]}***{name_part[-1]}@{domain_part}'
        else:
            return f'***@{domain_part}'
