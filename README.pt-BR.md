# Gestão de Clientes e Integração com Pipefy - Backend API 

🇺🇸 English version:
[README.md](./README.md)

Backend API para gerenciamento de clientes, processamento de webhooks e simulação de integração com a API GraphQL do Pipefy utilizando arquitetura em camadas, FastAPI e SQLAlchemy.

---

# Tecnologias Utilizadas

- Python 3.12+
- FastAPI
- SQLAlchemy
- SQLite
- Pytest
- Pydantic
- Simulação de Payload GraphQL (Pipefy)

---

# Arquitetura do Projeto

O projeto foi estruturado utilizando:

- Service Layer Pattern
- Repository Pattern
- Separation of Concerns

Responsabilidades das camadas:

| Camada | Responsabilidade |
|---|---|
| api/routes | Endpoints HTTP |
| schemas | Validação de request/response |
| services | Regras de negócio |
| repositories | Acesso ao banco de dados |
| graphql | Mutations GraphQL |
| core | Configuração/database/exceptions |

---

# Estrutura do Projeto

```bash
mundo-invest/
│
├── app/
│   ├── api/
│   │   └── routes/
│   │       ├── clients.py
│   │       └── webhooks.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── exceptions.py
│   │
│   ├── graphql/
│   │   └── mutations.py
│   │
│   ├── models/
│   │   ├── client.py
│   │   └── processed_event.py
│   │
│   ├── repositories/
│   │   ├── client_repository.py
│   │   └── event_repository.py
│   │
│   ├── schemas/
│   │   ├── client.py
│   │   └── webhook.py
│   │
│   ├── services/
│   │   ├── client_service.py
│   │   ├── webhook_service.py
│   │   └── pipefy_service.py
│   │
│   └── main.py
│
├── tests/
│   ├── conftest.py
│   ├── test_clients.py
│   └── test_webhooks.py
│
├── requirements.txt
├── README.md
└── README.pt-BR.md
```

---

# Funcionalidades Implementadas

## Criação de Cliente

Endpoint:

```http
POST /clientes
```

Funcionalidades:
- Validação de payload com Pydantic
- Validação de e-mail
- Persistência local com SQLite
- Status inicial:
  
```txt
"Aguardando Análise"
```

- Simulação da mutation GraphQL `createCard` do Pipefy

---

## Processamento de Webhook

Endpoint:

```http
POST /webhooks/pipefy/card-updated
```

Funcionalidades:
- Validação de idempotência
- Bloqueio de eventos duplicados
- Regra de negócio para cálculo de prioridade
- Atualização do status do cliente
- Simulação da mutation GraphQL `updateCardField`

Regras de negócio:

| Valor Patrimonial | Prioridade |
|---|---|
| >= 200000 | prioridade_alta |
| < 200000 | prioridade_normal |

---

# Modelagem GraphQL Pipefy

As mutations GraphQL foram modeladas seguindo a estrutura oficial da documentação pública do Pipefy.

Mutations implementadas:
- `createCard`
- `updateCardField`

Exemplo:

```graphql
mutation CreateCard($input: CreateCardInput!) {
  createCard(input: $input) {
    card {
      id
      title
    }
  }
}
```

---

# Execução Local

## 1. Clonar o repositório

```bash
git clone <repository_url>
```

---

## 2. Entrar na pasta do projeto

```bash
cd mundo-invest
```

---

## 3. Criar ambiente virtual

### Windows

```bash
python -m venv venv
```

Ativar:

```bash
venv\Scripts\activate
```

---

### Linux/MacOS

```bash
python3 -m venv venv
```

Ativar:

```bash
source venv/bin/activate
```

---

## 4. Instalar dependências

```bash
pip install -r requirements.txt
```

---

## 5. Executar a API

```bash
uvicorn app.main:app --reload
```

---

# Documentação Interativa da API (Swagger)

Acesse a interface interativa para testar os endpoints localmente:

```txt
http://127.0.0.1:8000/docs
```

---

# Executando os Testes

Executar todos os testes automatizados:

```bash
pytest -v
```

Resultado esperado:

```txt
3 passed
```

---

# Exemplos de Requisição

## 1. Criar Cliente

```bash
curl -X POST "http://127.0.0.1:8000/clientes" -H "Content-Type: application/json" -d "{\"cliente_nome\":\"João Silva\",\"cliente_email\":\"joao.silva@example.com\",\"tipo_solicitacao\":\"Atualização cadastral\",\"valor_patrimonio\":250000}"
```

---

## 2. Processar Webhook

```bash
curl -X POST "http://127.0.0.1:8000/webhooks/pipefy/card-updated" -H "Content-Type: application/json" -d "{\"event_id\":\"evt_123\",\"card_id\":\"card_456\",\"cliente_email\":\"joao.silva@example.com\",\"timestamp\":\"2026-05-18T12:00:00Z\"}"
```

---

# Testes Automatizados Implementados

Os seguintes cenários foram cobertos:

- Criação de cliente com payload válido
- Persistência no banco de dados
- Processamento de webhook
- Regra de negócio de prioridade
- Bloqueio de eventos duplicados
- Validação de idempotência

---

# Visão de Produção (AWS)

Para escalar a aplicação em produção, a arquitetura poderia evoluir para a seguinte estrutura na AWS:

## Camada de API
- Amazon API Gateway
- AWS Lambda atuando como camada de computação serverless para a aplicação FastAPI

## Camada de Banco de Dados
- Amazon RDS (PostgreSQL)
- DynamoDB para controle de idempotência/webhooks

## Processamento Assíncrono
- Amazon SQS para filas de processamento
- Dead Letter Queue (DLQ)

## Observabilidade
- Amazon CloudWatch Logs
- AWS X-Ray

## Segurança
- AWS Secrets Manager
- IAM Roles

## Estratégia de Escalabilidade (Arquitetura Orientada a Eventos)

Para suportar grandes volumes de requisições e garantir a tolerância a falhas, o processamento dos webhooks foi desenhado seguindo o modelo de **Arquitetura Orientada a Eventos (EDA)**, estruturado nos seguintes passos:

1. **Ingresso e Roteamento:** O **Amazon API Gateway** recebe a requisição HTTP do webhook disparado pelo Pipefy e a encaminha para uma função **AWS Lambda** de triagem.
2. **Validação de Payload:** A Lambda executa a validação sintática do JSON utilizando os schemas do **Pydantic**.
3. **Verificação de Idempotência (Camada Rápida):** Antes de qualquer processamento, a Lambda consulta o **Amazon DynamoDB** utilizando o `event_id` como chave de partição (*Partition Key*). Se o evento já constar no banco de chave-valor, a execução é interrompida imediatamente, retornando um status de sucesso (`200 OK` ou `204 No Content`) para o Pipefy, evitando processamento duplicado e desperdício de recursos computacionais.
4. **Desacoplamento por Mensageria:** Sendo um evento inédito, o ID é registrado no DynamoDB com status *"Em Processamento"* e o payload é postado em uma fila do **Amazon SQS (Simple Queue Service)**. Isso desacopla a API e protege o banco de dados relacional contra picos de concorrência (*throttling*).
5. **Processamento Assíncrono:** Um pool de **Workers Lambda** é acionado pelo SQS para consumir as mensagens da fila de forma assíncrona e controlada.
6. **Persistência Relacional:** O Worker Lambda aplica as regras de negócio (cálculo de prioridade por patrimônio) e atualiza o status do cliente no **Amazon RDS (PostgreSQL)**.
7. **Integração Resiliente:** Por fim, o Worker executa as mutations de atualização na API GraphQL do Pipefy. Caso a API do Pipefy esteja fora do ar, o SQS retém a mensagem para novas tentativas automáticas (*retries*). Se a falha persistir após o limite configurado, a mensagem é movida para uma **DLQ (Dead Letter Queue)** para análise manual, garantindo que nenhum dado seja perdido.

**Benefícios:**
- **Escalabilidade:** Arquitetura totalmente serverless que acompanha a demanda elasticamente.
- **Tolerância a falhas:** Isolamento de erros externos através de filas.
- **Retry automático:** Mecanismo nativo do SQS para reprocessamento sem perda de dados.
- **Melhor concorrência:** Proteção do banco relacional (RDS) contra picos de acessos.

---

# Observações Técnicas

- O projeto utiliza banco isolado para testes.
- A camada de service não depende diretamente de HTTPException.
- Repository Pattern foi utilizado para abstrair persistência.
- Os payloads GraphQL seguem a modelagem oficial do Pipefy.

---

# Autor

Wellington Ferreira

````