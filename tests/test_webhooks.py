def test_webhook_process_high_priority(client):

    client_payload = {
        "cliente_nome": "João Silva",
        "cliente_email": "joao.silva@example.com",
        "tipo_solicitacao": "Atualização cadastral",
        "valor_patrimonio": 250000
    }

    create_response = client.post("/clientes", json=client_payload)

    assert create_response.status_code == 201

    webhook_payload = {
        "event_id": "evt_123",
        "card_id": "card_456",
        "cliente_email": "joao.silva@example.com",
        "timestamp": "2026-05-18T12:00:00Z"
    }

    webhook_response = client.post("/webhooks/pipefy/card-updated", json=webhook_payload)

    assert webhook_response.status_code == 200

    data = webhook_response.json()

    assert data["message"] == "Webhook processed successfully."

    assert data["client"]["status"] == "Processado"

    assert data["client"]["prioridade"] == "prioridade_alta"
    
def test_webhook_duplicate_event(client):

    client_payload = {
        "cliente_nome": "Maria Souza",
        "cliente_email": "maria.souza@example.com",
        "tipo_solicitacao": "Portabilidade",
        "valor_patrimonio": 150000
    }

    create_response = client.post("/clientes", json=client_payload)

    assert create_response.status_code == 201

    webhook_payload = {
        "event_id": "evt_duplicate",
        "card_id": "card_999",
        "cliente_email": "maria.souza@example.com",
        "timestamp": "2026-05-18T12:00:00Z"
    }

    first_response = client.post("/webhooks/pipefy/card-updated", json=webhook_payload)

    assert first_response.status_code == 200

    second_response = client.post("/webhooks/pipefy/card-updated", json=webhook_payload)

    assert second_response.status_code == 400

    data = second_response.json()

    assert data["detail"] == "Webhook event already processed."