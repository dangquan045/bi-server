
from __future__ import annotations
from typing import Union, Dict
from sqlalchemy import Column, Integer, String, Text, Boolean, Date, DateTime, TIMESTAMP, Float, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from src.models.rds.database import BaseModel

class B2C2BAccountTable(BaseModel):
    __tablename__ = "b2c2b_account"
    id = Column(Integer, primary_key=True, unique=True)
    full_name = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    account_type = Column(String, nullable=True)
    organization_name = Column(String, nullable=True)
    lead_source = Column(String, nullable=True)
    expected_number_of_learner = Column(String, nullable=True)
    tracking = Column(MutableDict.as_mutable(JSONB), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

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

class ZohoGoogleAdsDemographic(BaseModel):
    __tablename__ = "zoho_google_ads_demographic"
    lead_id = Column(String, primary_key=True, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    lead_created_time = Column(DateTime)
    conversion_date = Column(Date, nullable=True)
    UTM_Campaign = Column(String)
    campaign_id = Column(String)
    UTM_Medium = Column(String)
    adset_id = Column(String)
    ad_group_ad_id = Column(String, nullable=True)
    gclid = Column(Text, nullable=False)
    geo = Column(String, nullable=True)
    G_Ad_Type = Column(String)
    G_Device_Type = Column(String)
    G_Matchtype = Column(String)
    G_Keyword = Column(String)
    video_title = Column(String)
    placement = Column(String)
    is_updated = Column(Boolean)
    deal_id = Column(String)
    deal_package = Column(String)
    deal_amount = Column(String)
    payment_method = Column(String)
    is_closed_won = Column(Boolean, default=False)
    closing_date = Column(Date)
    num_of_try = Column(Integer, default=0)

    @classmethod
    def save_and_count_num_of_try(cls, db_session: Session, db_obj: dict, lead_id: str):
        cls.save(db_session, db_obj)
        
        i = db_session.query(cls).filter(cls.lead_id == lead_id).first()
        if i:
            num_of_try = i.__dict__['num_of_try']
            if num_of_try == 4:
                db_obj["is_updated"] = True
            update_obj = {
                **db_obj,
                'num_of_try': num_of_try + 1
            }
            cls.update(db_session, update_obj)

    @classmethod
    def get_gclid(cls, db_session: Session):
        return db_session.query(cls).filter(cls.is_updated == False()).all()

    @classmethod
    def get_tracking_informations(cls, session: Session, lead_id: str) -> Union[Dict, None]:
        is_exist = session.query(cls).filter(cls.lead_id == lead_id).first()
        return None if is_exist else is_exist.__dict__

class VNPancake(BaseModel):
    __tablename__ = "vn_pancake_table"
    pancake_id = Column(String, primary_key=True, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    lead_id = Column(String)
    data = Column(MutableDict.as_mutable(JSONB))
    deal_id = Column(String, nullable=True)

    @classmethod
    def get_pancake_id(cls, db_session: Session, pancake_id: str):
        is_exist = db_session.query(cls).filter(cls.pancake_id == pancake_id).first()
        return is_exist.__dict__["pancake_id"] if is_exist else None

    @classmethod
    def get_object_by_pancake_id(cls, db_session: Session, pancake_id: str):
        is_exist = db_session.query(cls).filter(cls.pancake_id == pancake_id).first()
        return is_exist.__dict__ if is_exist else None

    @classmethod
    def get_object_by_lead_id(cls, db_session: Session, lead_id: str):
        is_exist = db_session.query(cls).filter(cls.lead_id == lead_id).first()
        return is_exist.__dict__ if is_exist else None

class LeadScoringTable(BaseModel):
    __tablename__ = "lead_scoring_model_new"

    created_at = Column(DateTime(timezone=True),
                        default=datetime.now(timezone.utc).replace(tzinfo=None),
                        nullable=False
                        )
    updated_at = Column(DateTime(timezone=True),
                        default=datetime.now(timezone.utc).replace(tzinfo=None),
                        onupdate=datetime.now(timezone.utc).replace(tzinfo=None),
                        nullable=False,
                        )
    lead_id = Column(String, index=True, primary_key=True, unique=True)
    lead_score = Column(Float)
    lead_phone = Column(String)
    lead_email = Column(String)
    lead_package = Column(String, nullable=True)
    lead_amount = Column(Float, nullable=True)
    lead_els = Column(String)
    lead_lead_source = Column(String, nullable=True)
    lead_utm_source = Column(String, nullable=True)
    lead_utm_medium = Column(String, nullable=True)
    lead_utm_campaign = Column(String, nullable=True)
    lead_utm_content = Column(String, nullable=True)
    lead_utm_term = Column(String, nullable=True)
    lead_campaign_id = Column(String, nullable=True)
    lead_adset_id = Column(String, nullable=True)
    lead_ads_id = Column(String, nullable=True)
    lead_user_agent = Column(String, nullable=True)
    deal_id = Column(String, index=True, nullable=True)
    deal_package = Column(String, nullable=True)
    deal_amount = Column(Float, nullable=True)
    deal_payment_method = Column(String, nullable=True)
    deal_stage = Column(String, nullable=True)
    telco = Column(String, nullable=True)
    starting_phone = Column(String, nullable=True)
    email_type = Column(String, nullable=True)
    os_version = Column(String, nullable=True)
    browser_type = Column(String, nullable=True)
    model_version = Column(String)
