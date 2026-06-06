from __future__ import annotations
from typing import Union, Dict, List

from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy import Column, Integer, Float, String, DateTime, Date, Boolean, Text, ForeignKey, TIMESTAMP, func, and_, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.sql.expression import false
from sqlalchemy.orm import Session, relationship

from src.models.rds.database import BaseModel

class VNAffiliateAccountTable(BaseModel):
    __tablename__ = "pm_affiliate_account"
    affiliate_id = Column(Integer, primary_key=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    full_name = Column(String, nullable=True)
    account = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    landing_page_link = Column(Text, nullable=True)
    tax_code = Column(String, nullable=True)
    id_code = Column(String, nullable=True)
    id_image_1 = Column(String, nullable=True)
    id_image_2 = Column(String, nullable=True)
    date_issued = Column(Date, nullable=True)
    place_issued = Column(String, nullable=True)
    bank_name = Column(String, nullable=True)
    bank_account_no = Column(String, nullable=True)
    bank_account_name = Column(String, nullable=True)
    bank_account_branch = Column(String, nullable=True)
    note_for_commission_term = Column(String, nullable=True)
    crm_account_id = Column(String, nullable=True)
    contract_type = Column(String, nullable=True)
    contract_date = Column(Date, nullable=True)
    affiliate_discount_code = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    affiliate_team_id = Column(String, nullable=True)
    utm_campaign = Column(String, nullable=True)
    utm_medium = Column(String, nullable=True)
    utm_source = Column(String, nullable=True)
    utm_content = Column(String, nullable=True)
    utm_term = Column(String, nullable=True)
    lead_source = Column(String, nullable=True)
    placement = Column(String, nullable=True)
    channel = Column(String, nullable=True)
    sub_channel = Column(String, nullable=True)
    country = Column(String, nullable=False, server_default='vn')
    shipping_street = Column(String, nullable=True)
    you_know_elsa = Column(String, nullable=True)
    you_used_elsa = Column(String, nullable=True)
    bank_account_type = Column(String, nullable=True)
    bank_branch_code = Column(String, nullable=True)
    bank_swift_code = Column(String, nullable=True)
    
    CONTRACT_TYPE_DIRECT = 'direct'
    CONTRACT_TYPE_TELESALES = 'telesales'

    @classmethod
    def get_crm_id_from_affiliate_id(cls, db_session: Session, affiliate_id):
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        return is_exist.__dict__["crm_account_id"] if is_exist else None

    @classmethod
    def check_affiliate_id(cls, db_session: Session, affiliate_id):
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        return True if is_exist else False

    @classmethod
    def get_affiliate_id(cls, db_session: Session, affiliate_id):
        aff_obj = {}
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        if is_exist:
            aff_obj["id"] = is_exist.__dict__["crm_account_id"]
            aff_obj["name"] = is_exist.__dict__["full_name"]
        return aff_obj if is_exist else None

    @classmethod
    def get_affiliate_obj(cls, db_session: Session, affiliate_id):
        try:
            is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
            return is_exist if is_exist else None
        except Exception as e:
            print(f"Error in get_affiliate_obj: {e}")
            db_session.rollback()
            return None
        finally:
            db_session.close()

    @classmethod
    def create_or_update_affiliate(cls, db_session: Session, db_obj: dict) -> Union[None, str]:
        cls.create_or_update(db_session, db_obj)

    @classmethod
    def get_affiliates(cls, db_session: Session, page: int = 0):
        try:
            per_page = 20
            affiliates: Union[List, None] = db_session.query(cls).order_by(VNAffiliateAccountTable.created_at.desc()).offset(page).limit(per_page).all()
            total_rows: int = db_session.query(func.count(VNAffiliateAccountTable.affiliate_id)).scalar()
            return {
                "total_rows": total_rows,
                "per_page": per_page,
                "affiliates": affiliates
            }
        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))
        
    @classmethod
    def get_affiliate_team_ids(cls, db_session: Session, affiliate_id: str):
        team_ids = [member.affiliate_id for member in db_session.query(cls.affiliate_id).filter(cls.affiliate_team_id == affiliate_id).all()]
        return team_ids

class THAffiliateAccountTable(BaseModel):
    __tablename__ = "pm_affiliate_account_th"
    affiliate_id = Column(Integer, primary_key=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    full_name = Column(String, nullable=True)
    account = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    landing_page_link = Column(Text, nullable=True)
    tax_code = Column(String, nullable=True)
    id_code = Column(String, nullable=True)
    id_image_1 = Column(String, nullable=True)
    id_image_2 = Column(String, nullable=True)
    date_issued = Column(Date, nullable=True)
    place_issued = Column(String, nullable=True)
    bank_name = Column(String, nullable=True)
    bank_account_no = Column(String, nullable=True)
    bank_account_name = Column(String, nullable=True)
    bank_account_branch = Column(String, nullable=True)
    note_for_commission_term = Column(String, nullable=True)
    crm_account_id = Column(String, nullable=True)
    contract_type = Column(String, nullable=True)
    contract_date = Column(Date, nullable=True)
    affiliate_discount_code = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    affiliate_team_id = Column(String, nullable=True)
    utm_campaign = Column(String, nullable=True)
    utm_medium = Column(String, nullable=True)
    utm_source = Column(String, nullable=True)
    utm_content = Column(String, nullable=True)
    utm_term = Column(String, nullable=True)
    lead_source = Column(String, nullable=True)
    placement = Column(String, nullable=True)
    channel = Column(String, nullable=True)
    sub_channel = Column(String, nullable=True)
    country = Column(String, nullable=False, server_default='th')
    CONTRACT_TYPE_DIRECT = 'direct'
    CONTRACT_TYPE_TELESALES = 'telesales'
    you_know_elsa = Column(String, nullable=True)
    you_used_elsa = Column(String, nullable=True)
    bank_account_type = Column(String, nullable=True)
    bank_branch_code = Column(String, nullable=True)
    bank_swift_code = Column(String, nullable=True)

    @classmethod
    def get_crm_id_from_affiliate_id(cls, db_session: Session, affiliate_id):
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        return is_exist.__dict__["crm_account_id"] if is_exist else None

    @classmethod
    def check_affiliate_id(cls, db_session: Session, affiliate_id):
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        return True if is_exist else False

    @classmethod
    def get_affiliate_id(cls, db_session: Session, affiliate_id):
        aff_obj = {}
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        if is_exist:
            aff_obj["id"] = is_exist.__dict__["crm_account_id"]
            aff_obj["name"] = is_exist.__dict__["full_name"]
        return aff_obj if is_exist else None

    @classmethod
    def get_affiliate_obj(cls, db_session: Session, affiliate_id):
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        return is_exist if is_exist else None

    @classmethod
    def create_or_update_affiliate(cls, db_session: Session, db_obj: dict) -> Union[None, str]:
        cls.create_or_update(db_session, db_obj)

    @classmethod
    def get_affiliates(cls, db_session: Session, page: int = 0):
        try:
            per_page = 20
            affiliates: Union[List, None] = db_session.query(cls).order_by(THAffiliateAccountTable.created_at.desc()).offset(page).limit(per_page).all()
            total_rows: int = db_session.query(func.count(THAffiliateAccountTable.affiliate_id)).scalar()
            return {
                "total_rows": total_rows,
                "per_page": per_page,
                "affiliates": affiliates
            }
        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))
        
    @classmethod
    def get_affiliate_team_ids(cls, db_session: Session, affiliate_id: str):
        team_ids : list = []
        members_data = db_session.query(cls.affiliate_id).filter(cls.affiliate_team_id == affiliate_id).all()
        for member in members_data:
            team_ids.append(member.affiliate_id)
        return team_ids
class IDAffiliateAccountTable(BaseModel):
    __tablename__ = "pm_affiliate_account_id"
    affiliate_id = Column(Integer, primary_key=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    full_name = Column(String, nullable=True)
    account = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    landing_page_link = Column(Text, nullable=True)
    tax_code = Column(String, nullable=True)
    id_code = Column(String, nullable=True)
    id_image_1 = Column(String, nullable=True)
    id_image_2 = Column(String, nullable=True)
    date_issued = Column(Date, nullable=True)
    place_issued = Column(String, nullable=True)
    bank_name = Column(String, nullable=True)
    bank_account_no = Column(String, nullable=True)
    bank_account_name = Column(String, nullable=True)
    bank_account_branch = Column(String, nullable=True)
    note_for_commission_term = Column(String, nullable=True)
    crm_account_id = Column(String, nullable=True)
    contract_type = Column(String, nullable=True)
    contract_date = Column(Date, nullable=True)
    affiliate_discount_code = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    affiliate_team_id = Column(String, nullable=True)
    utm_campaign = Column(String, nullable=True)
    utm_medium = Column(String, nullable=True)
    utm_source = Column(String, nullable=True)
    utm_content = Column(String, nullable=True)
    utm_term = Column(String, nullable=True)
    lead_source = Column(String, nullable=True)
    placement = Column(String, nullable=True)
    channel = Column(String, nullable=True)
    sub_channel = Column(String, nullable=True)
    country = Column(String, nullable=False, server_default='th')
    CONTRACT_TYPE_DIRECT = 'direct'
    CONTRACT_TYPE_TELESALES = 'telesales'
    you_know_elsa = Column(String, nullable=True)
    you_used_elsa = Column(String, nullable=True)
    bank_account_type = Column(String, nullable=True)
    bank_branch_code = Column(String, nullable=True)
    bank_swift_code = Column(String, nullable=True)

    @classmethod
    def get_crm_id_from_affiliate_id(cls, db_session: Session, affiliate_id):
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        return is_exist.__dict__["crm_account_id"] if is_exist else None

    @classmethod
    def check_affiliate_id(cls, db_session: Session, affiliate_id):
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        return True if is_exist else False

    @classmethod
    def get_affiliate_id(cls, db_session: Session, affiliate_id):
        aff_obj = {}
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        if is_exist:
            aff_obj["id"] = is_exist.__dict__["crm_account_id"]
            aff_obj["name"] = is_exist.__dict__["full_name"]
        return aff_obj if is_exist else None

    @classmethod
    def get_affiliate_obj(cls, db_session: Session, affiliate_id):
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        return is_exist if is_exist else None

    @classmethod
    def create_or_update_affiliate(cls, db_session: Session, db_obj: dict) -> Union[None, str]:
        cls.create_or_update(db_session, db_obj)

    @classmethod
    def get_affiliates(cls, db_session: Session, page: int = 0):
        try:
            per_page = 20
            affiliates: Union[List, None] = db_session.query(cls).order_by(IDAffiliateAccountTable.created_at.desc()).offset(page).limit(per_page).all()
            total_rows: int = db_session.query(func.count(IDAffiliateAccountTable.affiliate_id)).scalar()
            return {
                "total_rows": total_rows,
                "per_page": per_page,
                "affiliates": affiliates
            }
        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))
        
    @classmethod
    def get_affiliate_team_ids(cls, db_session: Session, affiliate_id: str):
        team_ids : list = []
        members_data = db_session.query(cls.affiliate_id).filter(cls.affiliate_team_id == affiliate_id).all()
        for member in members_data:
            team_ids.append(member.affiliate_id)
        return team_ids

class TWAffiliateAccountTable(BaseModel):
    __tablename__ = "pm_affiliate_account_tw"
    affiliate_id = Column(Integer, primary_key=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    full_name = Column(String, nullable=True)
    account = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    landing_page_link = Column(Text, nullable=True)
    tax_code = Column(String, nullable=True)
    id_code = Column(String, nullable=True)
    id_image_1 = Column(String, nullable=True)
    id_image_2 = Column(String, nullable=True)
    date_issued = Column(Date, nullable=True)
    place_issued = Column(String, nullable=True)
    bank_name = Column(String, nullable=True)
    bank_account_no = Column(String, nullable=True)
    bank_account_name = Column(String, nullable=True)
    bank_account_branch = Column(String, nullable=True)
    note_for_commission_term = Column(String, nullable=True)
    crm_account_id = Column(String, nullable=True)
    contract_type = Column(String, nullable=True)
    contract_date = Column(Date, nullable=True)
    affiliate_discount_code = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    affiliate_team_id = Column(String, nullable=True)
    utm_campaign = Column(String, nullable=True)
    utm_medium = Column(String, nullable=True)
    utm_source = Column(String, nullable=True)
    utm_content = Column(String, nullable=True)
    utm_term = Column(String, nullable=True)
    lead_source = Column(String, nullable=True)
    placement = Column(String, nullable=True)
    channel = Column(String, nullable=True)
    sub_channel = Column(String, nullable=True)
    country = Column(String, nullable=False, server_default='th')
    CONTRACT_TYPE_DIRECT = 'direct'
    CONTRACT_TYPE_TELESALES = 'telesales'
    you_know_elsa = Column(String, nullable=True)
    you_used_elsa = Column(String, nullable=True)
    bank_account_type = Column(String, nullable=True)
    bank_branch_code = Column(String, nullable=True)
    bank_swift_code = Column(String, nullable=True)

    @classmethod
    def get_crm_id_from_affiliate_id(cls, db_session: Session, affiliate_id):
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        return is_exist.__dict__["crm_account_id"] if is_exist else None

    @classmethod
    def check_affiliate_id(cls, db_session: Session, affiliate_id):
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        return True if is_exist else False

    @classmethod
    def get_affiliate_id(cls, db_session: Session, affiliate_id):
        aff_obj = {}
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        if is_exist:
            aff_obj["id"] = is_exist.__dict__["crm_account_id"]
            aff_obj["name"] = is_exist.__dict__["full_name"]
        return aff_obj if is_exist else None

    @classmethod
    def get_affiliate_obj(cls, db_session: Session, affiliate_id):
        is_exist = db_session.query(cls).filter(cls.affiliate_id == affiliate_id).first()
        return is_exist if is_exist else None

    @classmethod
    def create_or_update_affiliate(cls, db_session: Session, db_obj: dict) -> Union[None, str]:
        cls.create_or_update(db_session, db_obj)

    @classmethod
    def get_affiliates(cls, db_session: Session, page: int = 0):
        try:
            per_page = 20
            affiliates: Union[List, None] = db_session.query(cls).order_by(TWAffiliateAccountTable.created_at.desc()).offset(page).limit(per_page).all()
            total_rows: int = db_session.query(func.count(TWAffiliateAccountTable.affiliate_id)).scalar()
            return {
                "total_rows": total_rows,
                "per_page": per_page,
                "affiliates": affiliates
            }
        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))
        
    @classmethod
    def get_affiliate_team_ids(cls, db_session: Session, affiliate_id: str):
        team_ids : list = []
        members_data = db_session.query(cls.affiliate_id).filter(cls.affiliate_team_id == affiliate_id).all()
        for member in members_data:
            team_ids.append(member.affiliate_id)
        return team_ids

class VNAffiliateReferenceTable(BaseModel):
    __tablename__ = "pm_affiliate_reference"
    lead_id = Column(String, primary_key=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    # crm_data
    affiliate_id = Column(Integer, ForeignKey("pm_affiliate_account.affiliate_id"), nullable=False)
    full_name = Column(String, nullable=False)
    phone_number = Column(String, nullable=False)
    email = Column(String, nullable=False)
    package = Column(String, nullable=False)
    amount = Column(Integer, nullable=False)
    other_data = Column(MutableDict.as_mutable(JSONB), nullable=True)
    lead_source = Column(String, nullable=True)
    utm_source = Column(String, nullable=True)
    utm_medium = Column(String, nullable=True)
    utm_campaign = Column(String, nullable=True)
    utm_content = Column(String, nullable=True)
    utm_term = Column(String, nullable=True)
    discount_code = Column(String, nullable=True)
    discount_code_selling_price = Column(String, nullable=True)
    deal_id = Column(String, nullable=True)
    deal_amount = Column(Float, nullable=True)
    deal_package = Column(String, nullable=True)
    deal_total_e3 = Column(Integer, nullable=True)
    deal_owner = Column(String, nullable=True)
    deal_stage = Column(String, nullable=True)
    deal_closing_date = Column(Date, nullable=True)
    deal_created_time_c3 = Column(DateTime, nullable=True)
    lead_payout_date = Column(Date, nullable=True)
    lead_payout_status = Column(String, nullable=True)
    
    
    @classmethod
    def get_lead_by_id(cls, db_session: Session, lead_id: str):
        is_exist = db_session.query(cls).filter(cls.lead_id == lead_id).first()
        return is_exist.__dict__ if is_exist else None

    @classmethod
    def get_aff_dashboard(cls, db_session: Session, affiliate_ids):
        try:
            affiliates: Union[List, None] = db_session.query(cls).order_by(VNAffiliateReferenceTable.created_at.desc()).filter(cls.affiliate_id.in_(affiliate_ids)).all()
            
            return affiliates if len(affiliates) > 0 else None
        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))
    
    @classmethod
    def get_all_leads(cls, db_session: Session, page: int = 1):
        per_page = 20
        try:
            leads: Union[List, None] = db_session.query(cls).order_by(VNAffiliateReferenceTable.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
            total_rows = db_session.query(func.count(VNAffiliateReferenceTable.lead_id)).scalar()
            return {
                "total_rows": total_rows,
                "per_page": per_page,
                "leads": leads
            }
        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))
        
    @classmethod
    def check_phone_submit(cls, db_session: Session, phone: str, lead_source=""):
        result = db_session.query(cls) \
            .order_by(cls.created_at.desc()) \
            .filter(cls.phone_number == phone, cls.lead_source == lead_source) \
            .first()
        if result:
            _now = datetime.utcnow().replace(tzinfo=None)
            time_check = _now - result.created_at
            if time_check.total_seconds() / 60 < 1440:
                return result
        return False


class THAffiliateReferenceTable(BaseModel):
    __tablename__ = "pm_affiliate_reference_th"
    lead_id = Column(String, primary_key=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    # crm_data
    affiliate_id = Column(Integer, ForeignKey("pm_affiliate_account_th.affiliate_id"), nullable=False)
    full_name = Column(String, nullable=False)
    phone_number = Column(String, nullable=False)
    email = Column(String, nullable=False)
    package = Column(String, nullable=False)
    amount = Column(Integer, nullable=False)
    other_data = Column(MutableDict.as_mutable(JSONB), nullable=True)
    lead_source = Column(String, nullable=True)
    utm_source = Column(String, nullable=True)
    utm_medium = Column(String, nullable=True)
    utm_campaign = Column(String, nullable=True)
    utm_content = Column(String, nullable=True)
    utm_term = Column(String, nullable=True)
    discount_code = Column(String, nullable=True)
    discount_code_selling_price = Column(String, nullable=True)
    deal_id = Column(String, nullable=True)
    deal_amount = Column(Float, nullable=True)
    deal_package = Column(String, nullable=True)
    deal_total_e3 = Column(Integer, nullable=True)
    deal_owner = Column(String, nullable=True)
    deal_stage = Column(String, nullable=True)
    deal_closing_date = Column(Date, nullable=True)
    deal_created_time_c3 = Column(DateTime, nullable=True)
    lead_payout_date = Column(Date, nullable=True)
    lead_payout_status = Column(String, nullable=True)
    
    
    @classmethod
    def get_lead_by_id(cls, db_session: Session, lead_id: str):
        is_exist = db_session.query(cls).filter(cls.lead_id == lead_id).first()
        return is_exist.__dict__ if is_exist else None

    @classmethod
    def get_aff_dashboard(cls, db_session: Session, affiliate_ids):
        try:
            affiliates: Union[List, None] = db_session.query(cls).order_by(THAffiliateReferenceTable.created_at.desc()).filter(cls.affiliate_id.in_(affiliate_ids)).all()
            
            return affiliates if len(affiliates) > 0 else None
        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))
    
    @classmethod
    def get_all_leads(cls, db_session: Session, page: int = 1):
        per_page = 20
        try:
            leads: Union[List, None] = db_session.query(cls).order_by(THAffiliateReferenceTable.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
            total_rows = db_session.query(func.count(THAffiliateReferenceTable.lead_id)).scalar()
            return {
                "total_rows": total_rows,
                "per_page": per_page,
                "leads": leads
            }
        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))
        
    @classmethod
    def check_phone_submit(cls, db_session: Session, phone: str, lead_source=""):
        result = db_session.query(cls) \
            .order_by(cls.created_at.desc()) \
            .filter(cls.phone_number == phone, cls.lead_source == lead_source) \
            .first()
        if result:
            _now = datetime.utcnow().replace(tzinfo=None)
            time_check = _now - result.created_at
            if time_check.total_seconds() / 60 < 1440:
                return result
        return False
class IDAffiliateReferenceTable(BaseModel):
    __tablename__ = "pm_affiliate_reference_id"
    lead_id = Column(String, primary_key=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    # crm_data
    affiliate_id = Column(Integer, ForeignKey("pm_affiliate_account_id.affiliate_id"), nullable=False)
    full_name = Column(String, nullable=False)
    phone_number = Column(String, nullable=False)
    email = Column(String, nullable=False)
    package = Column(String, nullable=False)
    amount = Column(Integer, nullable=False)
    other_data = Column(MutableDict.as_mutable(JSONB), nullable=True)
    lead_source = Column(String, nullable=True)
    utm_source = Column(String, nullable=True)
    utm_medium = Column(String, nullable=True)
    utm_campaign = Column(String, nullable=True)
    utm_content = Column(String, nullable=True)
    utm_term = Column(String, nullable=True)
    discount_code = Column(String, nullable=True)
    discount_code_selling_price = Column(String, nullable=True)
    deal_id = Column(String, nullable=True)
    deal_amount = Column(Float, nullable=True)
    deal_package = Column(String, nullable=True)
    deal_total_e3 = Column(Integer, nullable=True)
    deal_owner = Column(String, nullable=True)
    deal_stage = Column(String, nullable=True)
    deal_closing_date = Column(Date, nullable=True)
    deal_created_time_c3 = Column(DateTime, nullable=True)
    lead_payout_date = Column(Date, nullable=True)
    lead_payout_status = Column(String, nullable=True)
    
    
    @classmethod
    def get_lead_by_id(cls, db_session: Session, lead_id: str):
        is_exist = db_session.query(cls).filter(cls.lead_id == lead_id).first()
        return is_exist.__dict__ if is_exist else None

    @classmethod
    def get_aff_dashboard(cls, db_session: Session, affiliate_ids):
        try:
            affiliates: Union[List, None] = db_session.query(cls).order_by(IDAffiliateReferenceTable.created_at.desc()).filter(cls.affiliate_id.in_(affiliate_ids)).all()
            
            return affiliates if len(affiliates) > 0 else None
        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))
    
    @classmethod
    def get_all_leads(cls, db_session: Session, page: int = 1):
        per_page = 20
        try:
            leads: Union[List, None] = db_session.query(cls).order_by(IDAffiliateReferenceTable.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
            total_rows = db_session.query(func.count(IDAffiliateReferenceTable.lead_id)).scalar()
            return {
                "total_rows": total_rows,
                "per_page": per_page,
                "leads": leads
            }
        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))
        
    @classmethod
    def check_phone_submit(cls, db_session: Session, phone: str, lead_source=""):
        result = db_session.query(cls) \
            .order_by(cls.created_at.desc()) \
            .filter(cls.phone_number == phone, cls.lead_source == lead_source) \
            .first()
        if result:
            _now = datetime.utcnow().replace(tzinfo=None)
            time_check = _now - result.created_at
            if time_check.total_seconds() / 60 < 1440:
                return result
        return False

class TWAffiliateReferenceTable(BaseModel):
    __tablename__ = "pm_affiliate_reference_tw"
    lead_id = Column(String, primary_key=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    # crm_data
    affiliate_id = Column(Integer, ForeignKey("pm_affiliate_account_tw.affiliate_id"), nullable=False)
    full_name = Column(String, nullable=False)
    phone_number = Column(String, nullable=False)
    email = Column(String, nullable=False)
    package = Column(String, nullable=False)
    amount = Column(Integer, nullable=False)
    other_data = Column(MutableDict.as_mutable(JSONB), nullable=True)
    lead_source = Column(String, nullable=True)
    utm_source = Column(String, nullable=True)
    utm_medium = Column(String, nullable=True)
    utm_campaign = Column(String, nullable=True)
    utm_content = Column(String, nullable=True)
    utm_term = Column(String, nullable=True)
    discount_code = Column(String, nullable=True)
    discount_code_selling_price = Column(String, nullable=True)
    deal_id = Column(String, nullable=True)
    deal_amount = Column(Float, nullable=True)
    deal_package = Column(String, nullable=True)
    deal_total_e3 = Column(Integer, nullable=True)
    deal_owner = Column(String, nullable=True)
    deal_stage = Column(String, nullable=True)
    deal_closing_date = Column(Date, nullable=True)
    deal_created_time_c3 = Column(DateTime, nullable=True)
    lead_payout_date = Column(Date, nullable=True)
    lead_payout_status = Column(String, nullable=True)
    
    
    @classmethod
    def get_lead_by_id(cls, db_session: Session, lead_id: str):
        is_exist = db_session.query(cls).filter(cls.lead_id == lead_id).first()
        return is_exist.__dict__ if is_exist else None

    @classmethod
    def get_aff_dashboard(cls, db_session: Session, affiliate_ids):
        try:
            affiliates: Union[List, None] = db_session.query(cls).order_by(TWAffiliateReferenceTable.created_at.desc()).filter(cls.affiliate_id.in_(affiliate_ids)).all()
            
            return affiliates if len(affiliates) > 0 else None
        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))
    
    @classmethod
    def get_all_leads(cls, db_session: Session, page: int = 1):
        per_page = 20
        try:
            leads: Union[List, None] = db_session.query(cls).order_by(TWAffiliateReferenceTable.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
            total_rows = db_session.query(func.count(TWAffiliateReferenceTable.lead_id)).scalar()
            return {
                "total_rows": total_rows,
                "per_page": per_page,
                "leads": leads
            }
        except SQLAlchemyError as ex:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=repr(ex))
        
    @classmethod
    def check_phone_submit(cls, db_session: Session, phone: str, lead_source=""):
        result = db_session.query(cls) \
            .order_by(cls.created_at.desc()) \
            .filter(cls.phone_number == phone, cls.lead_source == lead_source) \
            .first()
        if result:
            _now = datetime.utcnow().replace(tzinfo=None)
            time_check = _now - result.created_at
            if time_check.total_seconds() / 60 < 1440:
                return result
        return False