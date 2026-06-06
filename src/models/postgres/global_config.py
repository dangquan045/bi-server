from __future__ import annotations
from typing import Union, List

from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy import Column, String, DateTime, Integer
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.models.rds.database import BaseModel

class GlobalConfigTable(BaseModel):
    __tablename__ = "elsa_global_config"
    id = Column(Integer, primary_key=True, unique=True)
    key_name = Column(String, unique=True)
    value = Column(String, nullable=False)
    description = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow(), onupdate=datetime.utcnow(), nullable=False)

    @classmethod
    def save_obj(cls, db_session: Session, db_obj: dict) -> Union[None, str]:
        key_name = db_obj.get('key_name')
        if not cls._check_unique_key(db_session, key=key_name):
            cls.create_or_update(db_session, db_obj)
            return True
        else:
            return False

    @classmethod
    def _check_unique_key(cls, db_session: Session, key) -> bool:
        is_exist = db_session.query(cls).filter(cls.key_name == key).first()
        return True if is_exist else False

    @classmethod
    def get_all_global_config(cls, db_session=Session):
        try:
            config: Union[List, None] = db_session.query(cls).all()
            return config
        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))

    @classmethod
    def get_config_by_key(cls, db_session: Session, key_name):
        is_exist = db_session.query(cls).filter(cls.key_name == key_name).first()
        return is_exist if is_exist else None
    
    @classmethod
    def delete_config(cls, db_session: Session, id):
        return cls.delete(db_session, id)