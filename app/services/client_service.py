from sqlalchemy.orm import Session
from app.core.exceptions import ClientAlreadyExistsException
from app.schemas.client import ClientCreate
from app.repositories.client_repository import create_client, get_client_by_email
from app.services.pipefy_service import build_create_card_payload

def create_new_client(db: Session, client_data: ClientCreate) -> dict:
    existing_client = get_client_by_email(db, client_data.cliente_email)

    if existing_client:
        raise ClientAlreadyExistsException()

    client = create_client(db, client_data)

    pipefy_payload = build_create_card_payload(client)

    return {"client": client, "pipefy_payload": pipefy_payload}
    
    