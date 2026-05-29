def test_create_client_success(client):

    payload = {
        "cliente_nome": "João Silva",
        "cliente_email": "joao.silva@example.com",
        "tipo_solicitacao": "Atualização cadastral",
        "valor_patrimonio": 250000
    }

    response = client.post("/clientes", json=payload)

    assert response.status_code == 201

    data = response.json()

    assert data["cliente_nome"] == payload["cliente_nome"]

    assert data["cliente_email"] == payload["cliente_email"]

    assert data["tipo_solicitacao"] == payload["tipo_solicitacao"]

    assert data["valor_patrimonio"] == payload["valor_patrimonio"]

    assert data["status"] == "Aguardando Análise"

    assert data["prioridade"] is None