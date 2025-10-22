from pydantic import BaseModel
from typing import Optional, Any, Dict


class InitData(BaseModel):
    telegram_user_id: Optional[str]
    init_data: Dict[str, Any]


class SubmitData(BaseModel):
    telegram_user_id: Optional[str]
    answers: Dict[str, Any]


class RegistrationOut(BaseModel):
    id: int
    telegram_user_id: Optional[str]
    init_data: Optional[Dict[str, Any]]
    answers: Optional[Dict[str, Any]]

    class Config:
        orm_mode = True
