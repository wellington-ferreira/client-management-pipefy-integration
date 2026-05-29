from sqlalchemy.orm import Session
from app.core.exceptions import ClientNotFoundException, DuplicateWebhookEventException
from app.schemas.webhook import PipefyWebhook
from app.repositories.client_repository import get_client_by_email, update_client_status_and_priority
from app.repositories.event_repository import get_event_by_event_id, create_processed_event
from app.services.pipefy_service import build_update_card_payload

def process_pipefy_webhook(db: Session, webhook_data: PipefyWebhook) -> dict:
    existing_event = get_event_by_event_id(db, webhook_data.event_id)

    if existing_event:
        raise DuplicateWebhookEventException()

    client = get_client_by_email(db, webhook_data.cliente_email)

    if not client:
        raise ClientNotFoundException()

    if client.valor_patrimonio >= 200000:
        prioridade = "prioridade_alta"
    else:
        prioridade = "prioridade_normal"

    updated_client = update_client_status_and_priority(
        db=db,
        client=client,
        status="Processado",
        prioridade=prioridade
    )

    create_processed_event(db, webhook_data.event_id)

    pipefy_payload = build_update_card_payload(
        card_id=webhook_data.card_id,
        status="Processado",
        prioridade=prioridade
    )

    return {"client": updated_client, "pipefy_payload": pipefy_payload}