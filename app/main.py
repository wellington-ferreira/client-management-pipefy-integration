from fastapi import FastAPI
from app.core.database import Base, engine
from app.api.routes.clients import router as clients_router
from app.api.routes.webhoooks import router as webhooks_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title='Mundo Invest API', version='1.0.0')

app.include_router(clients_router)
app.include_router(webhooks_router)

@app.get('/')
def health_check():
    return {'message': 'API running'}









