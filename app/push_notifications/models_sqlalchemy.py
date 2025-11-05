from sqlalchemy import Column, DateTime, String, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()


class NotificationModel(Base):
    __tablename__ = "notifications"

    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    body = Column(String, nullable=False)
    target_token = Column(String, nullable=False)
    data = Column(Text, nullable=True)
    scheduled_for = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False)
    status = Column(String, nullable=False)
    last_error = Column(Text, nullable=True)
