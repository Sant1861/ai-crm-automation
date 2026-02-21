from sqlalchemy import Column, Integer, String, Float
from database import Base

class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    company = Column(String)
    category = Column(String)
    confidence = Column(Float)
    status = Column(String)