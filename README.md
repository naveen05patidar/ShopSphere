# ShopSphere – Development Setup & Project Structure

## 1. Project Overview

ShopSphere is a microservices-based e-commerce application built using Python and FastAPI.

### Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.14.4 | Programming language |
| FastAPI | REST API development |
| Uvicorn | ASGI application server |
| MongoDB | NoSQL database |
| PyMongo | MongoDB connectivity |
| HTTPX | Inter-service HTTP communication |
| Pydantic | Data validation |
| Redis | Caching |
| RabbitMQ | Asynchronous messaging |
| Pytest | Automated testing |
| Ruff | Linting and formatting |

## 2. Project Folder Structure

```text
shopsphere/
│
├── api-gateway/
│   ├── app/
│   │   ├── routes/
│   │   ├── middleware/
│   │   ├── core/
│   │   └── main.py
│   ├── requirements.txt
│   └── .env.example
│
├── services/
│   │
│   ├── auth-service/
│   ├── user-service/
│   ├── product-service/
│   ├── cart-service/
│   ├── wishlist-service/
│   ├── order-service/
│   ├── inventory-service/
│   ├── payment-service/
│   ├── coupon-service/
│   ├── shipping-service/
│   ├── notification-service/
│   ├── review-service/
│   └── search-service/
│
├── shared/
│   └── common/
│       ├── logging/
│       ├── observability/
│       └── contracts/
│
├── infrastructure/
│   ├── mongodb/
│   ├── redis/
│   ├── rabbitmq/
│   └── nginx/
│
├── .venv/
├── .env.example
├── .gitignore
├── README.md
├── DEVELOPMENT_SETUP.md
├── requirements-dev.txt
├── requirements-lock.txt
├── pyproject.toml
└── docker-compose.yml
```

### Standard Microservice Structure

Every microservice follows this architecture:

```text
product-service/
│
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── routes/
│   │       └── router.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── exceptions.py
│   │
│   ├── database/
│   │   ├── connection.py
│   │   └── indexes.py
│   │
│   ├── models/
│   ├── schemas/
│   ├── repositories/
│   ├── services/
│   ├── clients/
│   └── main.py
│
├── tests/
│   ├── unit/
│   └── integration/
│
├── .env.example
├── requirements.txt
└── Dockerfile
```

### Folder Responsibilities

| Folder | Responsibility |
|---|---|
| api | REST endpoints and routing |
| core | Configuration, security and exceptions |
| database | Database connection and indexes |
| models | Database document models |
| schemas | Request and response validation |
| repositories | Database queries and operations |
| services | Business logic |
| clients | Communication with other microservices |
| tests | Unit and integration tests |

## 3. Microservices Overview

| Service | Responsibility |
|---|---|
| API Gateway | Central entry point for client requests |
| Auth Service | Authentication, JWT and authorization |
| User Service | Customer profiles and addresses |
| Product Service | Product catalog and management |
| Cart Service | Shopping cart management |
| Wishlist Service | Saved products |
| Order Service | Order creation and lifecycle |
| Inventory Service | Stock and inventory management |
| Payment Service | Payments and refunds |
| Coupon Service | Discounts and promotions |
| Shipping Service | Shipment and delivery tracking |
| Notification Service | Email and notifications |
| Review Service | Product ratings and reviews |
| Search Service | Product search and filtering |

## 4. Python Environment

**Python Version:** 3.14.4

Create virtual environment:

```bash
python3.14 -m venv .venv
```

Activate:

```bash
source .venv/bin/activate
```

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Verify:

```bash
python --version
```

## 5. Project Dependencies

### API Gateway

File: `api-gateway/requirements.txt`

```txt
fastapi
uvicorn[standard]
httpx
pydantic-settings
python-dotenv
```

### Product Service

File: `services/product-service/requirements.txt`

```txt
fastapi
uvicorn[standard]
pymongo
pydantic-settings
python-dotenv
```

### Order Service

File: `services/order-service/requirements.txt`

```txt
fastapi
uvicorn[standard]
httpx
pymongo
pydantic-settings
python-dotenv
```

### Development Dependencies

File: `requirements-dev.txt`

```txt
pytest
pytest-asyncio
ruff
```

## 6. Install Dependencies

```bash
pip install -r api-gateway/requirements.txt

pip install -r services/product-service/requirements.txt

pip install -r services/order-service/requirements.txt

pip install -r requirements-dev.txt
```

## 7. Verify Installation

```bash
pip list
```

Verify core imports:

```bash
python -c 'import fastapi, uvicorn, httpx, pymongo; print("All core packages imported successfully!")'
```

## 8. Installed Package Versions

Initial installation:

| Package | Version |
|---|---:|
| FastAPI | 0.168.4 |
| Uvicorn | 0.58.0 |
| HTTPX | 0.29.0 |
| PyMongo | 4.20.3 |
| Pydantic | 2.14.4 |
| Pydantic Settings | 2.16.4 |
| Python-dotenv | 1.2.4 |
| Pytest | 9.2.0 |
| Pytest-asyncio | 1.5.0 |
| Ruff | 0.17.8 |

## 9. Dependency Locking

Generate installed dependency versions:

```bash
pip freeze > requirements-lock.txt
```

Reinstall recorded versions:

```bash
pip install -r requirements-lock.txt
```

## 10. Architecture Decisions

1. Monorepo structure for managing all microservices.
2. Each microservice owns its database.
3. No direct database access between services.
4. HTTPX for initial synchronous request-response communication.
5. RabbitMQ for asynchronous event-driven communication in later phases.
6. Redis for caching.
7. Independent deployment capability for every service.
8. Docker and Kubernetes will be introduced in later development phases.

## 11. Development Progress

- [x] Python 3.14.4 environment configured
- [x] Virtual environment created
- [x] API Gateway dependencies installed
- [x] Product Service dependencies installed
- [x] Order Service dependencies installed
- [x] Development dependencies installed
- [x] Core package imports verified
- [ ] MongoDB local setup
- [ ] Product Service database connection
- [ ] Product CRUD APIs
- [ ] Order Service implementation
- [ ] API Gateway integration
- [ ] Authentication and authorization
- [ ] Inter-service communication
- [ ] RabbitMQ integration
- [ ] Redis integration
- [ ] Docker and deployment

---

**Project:** ShopSphere  
**Architecture:** Microservices  
**Backend:** FastAPI  
**Python:** 3.14.4  
**Database:** MongoDB  
**Development Mode:** Local
