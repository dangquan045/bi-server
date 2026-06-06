from pydantic import BaseModel
from typing import List, Any

class LeadsChangeInterface(BaseModel):
  field: str
  value: Any

class LeadsEntryInterface(BaseModel):
  id: str
  page_id: int
  campaign_id: int
  campaign_name: str
  adgroup_id: int
  adgroup_name: str
  ad_id: int
  ad_name: str
  create_time: int
  changes: List[LeadsChangeInterface]

class LeadsInputInterface(BaseModel):
  request_id: str
  object: int
  entry: List[LeadsEntryInterface]
  time: int