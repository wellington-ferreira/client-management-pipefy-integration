from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.webhook import PipefyWebhook
from app.services.webhook_service import process_pipefy_webhook
from app.core.exceptions import ClientNotFoundException, DuplicateWebhookEventException

router = APIRouter(prefix="/webhooks/pipefy", tags=["Webhooks"])

@router.post("/card-updated")
def pipefy_card_updated(webhook_data: PipefyWebhook, db: Session = Depends(get_db)):
    try:
        result = process_pipefy_webhook(db, webhook_data)

        print("\n=== PIPEFY UPDATE CARD PAYLOAD ===")
        print(result["pipefy_payload"])

        return {
            "message": "Webhook processed successfully.",
            "client": {
                "id": result["client"].id,
                "cliente_nome": result["client"].cliente_nome,
                "cliente_email": result["client"].cliente_email,
                "status": result["client"].status,
                "prioridade": result["client"].prioridade
            }
        }

    except DuplicateWebhookEventException as e:
        raise HTTPException(status_code=400, detail=e.detail)

    except ClientNotFoundException as e:
        raise HTTPException(status_code=404, detail=e.detail)