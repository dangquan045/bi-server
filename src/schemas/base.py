from pydantic import BaseModel


class CRMBase(BaseModel):
    token_hook: str

