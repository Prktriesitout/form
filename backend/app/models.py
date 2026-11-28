from sqlalchemy import Column, Integer, String, Text, DateTime 
from sqlalchemy.sql import func 

from .database import Base 

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), nullable=False)
    phone = Column(String(20), nullable=False)
    designation = Column(String(100), nullable=False)

    ai_joke = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
