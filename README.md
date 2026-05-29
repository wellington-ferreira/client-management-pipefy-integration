````markdown
# Client Management & Pipefy Integration - Backend API 

🇧🇷 Versão em português:
[README.pt-BR.md](./README.pt-BR.md)

Backend API developed for customer management, webhook processing, and simulated integration with Pipefy's GraphQL API using a layered architecture, FastAPI, and SQLAlchemy.

---

# Technologies Used

- Python 3.12+
- FastAPI
- SQLAlchemy
- SQLite
- Pytest
- Pydantic
- GraphQL Payload Simulation (Pipefy)

---

# Project Architecture

The project was structured using:

- Service Layer Pattern
- Repository Pattern
- Separation of Concerns

Project layers responsibilities:

| Layer | Responsibility |
|---|---|
| api/routes | HTTP endpoints |
| schemas | Request/response validation |
| services | Business rules |
| repositories | Database access |
| graphql | GraphQL mutations |
| core | Database/configuration/exceptions |

---

# Project Structure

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

# Features Implemented

## Client Creation

Endpoint:

```http
POST /clientes
```

Features:
- Payload validation using Pydantic
- Email validation
- Local persistence with SQLite
- Initial status:
  
```txt
"Awaiting Analysis"
```

- Pipefy GraphQL `createCard` mutation simulation

---

## Webhook Processing

Endpoint:

```http
POST /webhooks/pipefy/card-updated
```

Features:
- Webhook idempotency validation
- Duplicate event prevention
- Business rule for priority calculation
- Client status update
- Pipefy GraphQL `updateCardField` mutation simulation

Business rules:

| Patrimony Value | Priority |
|---|---|
| >= 200000 | high priority |
| < 200000 | normal priority |

---

# Pipefy GraphQL Modeling

The GraphQL mutations were modeled following the official Pipefy GraphQL documentation structure.

Implemented mutations:
- `createCard`
- `updateCardField`

Example:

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

# Local Execution

## 1. Clone the repository

```bash
git clone <repository_url>
```

---

## 2. Enter the project folder

```bash
cd mundo-invest
```

---

## 3. Create virtual environment

### Windows

```bash
python -m venv venv
```

Activate:

```bash
venv\Scripts\activate
```

---

### Linux/MacOS

```bash
python3 -m venv venv
```

Activate:

```bash
source venv/bin/activate
```

---

## 4. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 5. Run the API

```bash
uvicorn app.main:app --reload
```

---

# Interactive API Documentation (Swagger)

Access the interactive interface to test the endpoints locally:

```txt
http://127.0.0.1:8000/docs
```

---

# Running Tests

Run all automated tests:

```bash
pytest -v
```

Expected result:

```txt
3 passed
```

---

# Example Requests

## 1. Create Client

```bash
curl -X POST "http://127.0.0.1:8000/clientes" -H "Content-Type: application/json" -d "{\"cliente_nome\":\"João Silva\",\"cliente_email\":\"joao.silva@example.com\",\"tipo_solicitacao\":\"Atualização cadastral\",\"valor_patrimonio\":250000}"
```

---

## 2. Process Webhook

```bash
curl -X POST "http://127.0.0.1:8000/webhooks/pipefy/card-updated" -H "Content-Type: application/json" -d "{\"event_id\":\"evt_123\",\"card_id\":\"card_456\",\"cliente_email\":\"joao.silva@example.com\",\"timestamp\":\"2026-05-18T12:00:00Z\"}"
```

---

# Automated Tests Implemented

The following scenarios were covered:

- Client creation with valid payload
- Database persistence validation
- Webhook processing
- Priority business rules
- Duplicate webhook prevention
- Idempotency validation

---

# Production Architecture Vision (AWS)

For production scalability, the application could evolve to the following architecture on AWS:

## API Layer
- Amazon API Gateway
- AWS Lambda acting as a serverless compute layer for the FastAPI application

## Database Layer
- Amazon RDS (PostgreSQL) for relational persistence
- DynamoDB for idempotency/webhook control

## Queue/Event Processing
- Amazon SQS for asynchronous webhook processing
- Dead Letter Queue (DLQ) for failed events

## Monitoring
- Amazon CloudWatch Logs
- AWS X-Ray for tracing

## Security
- AWS Secrets Manager for credentials
- IAM Roles for permissions management

## Scalability Strategy (Event-Driven Architecture)

To support large volumes of requests and ensure fault tolerance, webhook processing was designed following the **Event-Driven Architecture (EDA)** model, structured in the following steps:

1. **Ingress and Routing:** The **Amazon API Gateway** receives the HTTP request from the webhook triggered by Pipefy and forwards it to an **AWS Lambda** triage function.

2. **Payload Validation:** The Lambda performs syntax validation of the JSON using **Pydantic** schemas.

3. **Idempotency Check (Fast Layer):** Before any processing, the Lambda queries the **Amazon DynamoDB** using the `event_id` as a partition key. If the event is already in the key-value database, execution is immediately interrupted, returning a success status (`200 OK` or `204 No Content`) to Pipefy, avoiding duplicate processing and wasted computational resources.
4. **Messaging Decoupling:** As it is a new event, the ID is registered in DynamoDB with the status *"In Processing"* and the payload is posted to an **Amazon SQS (Simple Queue Service)** queue. This decouples the API and protects the relational database against concurrency spikes (*throttling*).
5. **Asynchronous Processing:** A pool of **Lambda Workers** is triggered by SQS to consume messages from the queue asynchronously and in a controlled manner.
6. **Relational Persistence:** The Lambda Worker applies business rules (priority calculation by asset value) and updates the customer status in **Amazon RDS (PostgreSQL)**.
7. **Resilient Integration:** Finally, the Worker executes the update mutations in the Pipefy GraphQL API. If the Pipefy API is down, SQS retains the message for automatic retries. If the failure persists beyond the configured limit, the message is moved to a **DLQ (Dead Letter Queue)** for manual analysis, ensuring that no data is lost.

**Benefits:**
- **Scalability:** Fully serverless architecture that elastically scales with demand.
- **Fault Tolerance:** Isolation of external errors through queues.
- **Automatic Retry:** Native SQS mechanism for reprocessing without data loss.
- **Improved concurrency:** Protection of the relational database (RDS) against access spikes.

---

# Technical Notes

- The project uses isolated test database environments.
- Service layer does not directly depend on HTTP exceptions.
- Repository abstraction was implemented to isolate persistence logic.
- GraphQL payloads were structured following Pipefy official documentation patterns.

---

# Author

Wellington Ferreira

````
