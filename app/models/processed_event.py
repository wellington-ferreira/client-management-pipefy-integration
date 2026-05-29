from sqlalchemy import Column, String, Integer
from app.core.database import Base

class ProcessedEvent(Base):
    __tablename__ = 'processed_events'
    
    id = Column('id', Integer, primary_key=True, index=True)
    event_id = Column(String, unique=True, nullable=True, index=True)
    