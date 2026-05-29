from sqlalchemy.orm import Session
from app.models.client import Client
from app.schemas.client import ClientCreate

def create_client(db: Session, client_data: ClientCreate) -> Client:
    client = Client(
        cliente_nome = client_data.cliente_nome,
        cliente_email = client_data.cliente_email,
        tipo_solicitacao = client_data.tipo_solicitacao,
        valor_patrimonio = client_data.valor_patrimonio,
        status = 'Aguardando Análise'        
    )
    
    db.add(client)
    db.commit()
    db.refresh(client)
    
    return client

def get_client_by_email(db: Session, email: str) -> Client | None:
     return(db.query(Client).filter(Client.cliente_email == email).first())
 
def update_client_status_and_priority(db: Session, client: Client, status: str, prioridade: str) -> Client:
    client.status = status
    client.prioridade = prioridade
    
    db.commit()
    db.refresh(client)
    
    return client
    
 
 