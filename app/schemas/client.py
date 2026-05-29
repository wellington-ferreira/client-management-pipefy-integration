from pydantic import BaseModel, EmailStr
from typing import Optional

class ClientCreate(BaseModel):
    cliente_nome: str
    cliente_email: EmailStr
    tipo_solicitacao: str
    valor_patrimonio: float
    
class ClientResponse(BaseModel):
    id: int
    cliente_nome: str
    cliente_email: EmailStr
    tipo_solicitacao: str
    valor_patrimonio: float
    status: str
    prioridade: Optional[str]
    
    class config:
        from_attributes = True
    