from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.client import ClientCreate, ClientResponse
from app.services.client_service import create_new_client
from app.core.exceptions import ClientAlreadyExistsException

router = APIRouter(prefix="/clientes", tags=["Clientes"])

@router.post('', response_model=ClientResponse, status_code=201)
def create_client_endpoint(client_data: ClientCreate, db: Session = Depends(get_db)):
    try:
        result = create_new_client(db, client_data)

        print("\n=== PIPEFY CREATE CARD PAYLOAD ===")
        print(result["pipefy_payload"])

        return result["client"]

    except ClientAlreadyExistsException as e:
        raise HTTPException(status_code=400, detail=e.detail)
    