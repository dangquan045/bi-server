from __future__ import annotations
from typing import Union, Dict, List

from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy import Column, Integer, Float, String, DateTime, Date, Boolean, Text, ForeignKey, TIMESTAMP
from sqlalchemy import func, and_
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.sql.expression import false
from sqlalchemy.orm import Session, relationship

from src.models.rds.database import BaseModel

class PMBLOGTable(BaseModel):
    __tablename__ = "zoho_pm_blog"
    id = Column(String, primary_key=True, unique=True)
    full_name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    data = Column(MutableDict.as_mutable(JSONB))
    crm_record_id = Column(String, nullable=True)
    lead_source = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True),
                        default=datetime.utcnow(),
                        nullable=False
                        )
    updated_at = Column(DateTime(timezone=True),
                        default=datetime.utcnow(),
                        onupdate=datetime.utcnow(),
                        nullable=False,
                        )

    @classmethod
    def save_obj(cls, db_session: Session, obj: dict) -> bool:
        email = obj.get('email')
        lead_source = obj.get('lead_source')
        if not cls._check_unique_email(db_session, email, lead_source):
            cls.save(db_session, obj)
            return True
        else:
            return False

    @classmethod
    def _check_unique_email(cls, db_session: Session, email, lead_source) -> bool:
        if lead_source is None:
            is_exist = db_session.query(cls).filter(cls.email == email).first()
            return True if is_exist else False
        else:
            is_exist = db_session.query(cls).filter(
                cls.email == email,
                cls.lead_source == lead_source
            ).first()
            return True if is_exist else False

    @classmethod
    def update_crm_id(cls, db_session: Session, _id, update_obj: dict):
        try:
            db_session.query(cls).filter(cls.id == _id).update(update_obj)
            db_session.commit()

        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))