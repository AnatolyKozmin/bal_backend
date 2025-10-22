from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from .db import Base


class Registration(Base):
    __tablename__ = 'registrations'

    id = Column(Integer, primary_key=True, index=True)
    telegram_user_id = Column(String, index=True, nullable=True)
    init_data = Column(JSONB, nullable=True)
    answers = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
