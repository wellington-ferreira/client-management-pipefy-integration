from sqlalchemy.orm import Session
from app.models.processed_event import ProcessedEvent

def get_event_by_event_id(db: Session, event_id: str) -> ProcessedEvent | None:
    return(db.query(ProcessedEvent).filter(ProcessedEvent.event_id == event_id).first())

def create_processed_event(db: Session, event_id: str) -> ProcessedEvent:
    processed_event = ProcessedEvent(event_id = event_id)
    
    db.add(processed_event)
    db.commit()
    db.refresh(processed_event)
    
    return processed_event