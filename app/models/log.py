from sqlalchemy import Column, Integer, Text

from app.db import Base


class RequestLog(Base):
    __tablename__ = "request_logs"
    __table_args__ = {"extend_existing": True}
    id = Column(Integer, primary_key=True)
    request = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
