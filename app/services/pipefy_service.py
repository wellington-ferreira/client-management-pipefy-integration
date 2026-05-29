from app.models.client import Client
from app.graphql.mutations import CREATE_CARD_MUTATION, UPDATE_CARD_FIELD_MUTATION

def build_create_card_payload(client: Client) -> dict:
    variables = {
        "input": {
            "pipe_id": 2,
            "title": client.cliente_nome,
            "fields_attributes": [
                {
                    "field_id": "email",
                    "field_value": client.cliente_email
                },
                {
                    "field_id": "tipo_solicitacao",
                    "field_value": client.tipo_solicitacao
                },
                {
                    "field_id": "valor_patrimonio",
                    "field_value": str(client.valor_patrimonio)
                }
            ]
        }
    }

    return {"query": CREATE_CARD_MUTATION, "variables": variables}


def build_update_card_payload(card_id: str, status: str, prioridade: str) -> dict:
    status_payload = {
        "query": UPDATE_CARD_FIELD_MUTATION,
        "variables": {
            "input": {
                "card_id": card_id,
                "field_id": "status",
                "new_value": status
            }
        }
    }

    priority_payload = {
        "query": UPDATE_CARD_FIELD_MUTATION,
        "variables": {
            "input": {
                "card_id": card_id,
                "field_id": "prioridade",
                "new_value": [prioridade]
            }
        }
    }

    return {"status_update": status_payload, "priority_update": priority_payload}


# https://developers.pipefy.com/reference/create-a-card-with-the-required-fields-fulfilled

