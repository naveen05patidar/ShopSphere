# ShopSphere – Product Service Implementation Plan

**Document:** PRODUCT_SERVICE_PLAN.md  
**Project:** ShopSphere  
**Service:** Product Service  
**Version:** 1.0  
**Status:** Planned  
**Runtime:** Python 3.14.4  
**Framework:** FastAPI  
**Database:** MongoDB  
**Database Driver:** PyMongo Async

---

# 1. Overview

## 1.1 Purpose

The Product Service is responsible for managing the product catalog of ShopSphere.

It provides APIs for creating, updating, retrieving, searching, and managing products.

The service will be independently deployable and will own its MongoDB database.

## 1.2 Responsibilities

- Product creation and management.
- Product information and descriptions.
- Product categories and brands.
- Product images and media metadata.
- Product variants (size, color, storage, etc.).
- Product pricing.
- Product attributes and specifications.
- Product publication and availability status.
- Product listing, filtering, sorting, and pagination.
- Product validation and business rules.

## 1.3 Out of Scope

The following responsibilities belong to other microservices:

| Responsibility | Owner Service |
|---|---|
| Customer accounts | User Service |
| Authentication | Auth Service |
| Shopping cart | Cart Service |
| Stock quantity | Inventory Service |
| Order management | Order Service |
| Payment processing | Payment Service |
| Coupons and discounts | Coupon Service |
| Customer reviews | Review Service |
| Advanced search indexing | Search Service |

**Important architecture decision:** Product Service owns catalog information, not live inventory quantities. We will not store authoritative stock counts in the product documents.

---

# 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.14.4 | Application runtime |
| FastAPI | REST API framework |
| Uvicorn | ASGI server |
| PyMongo Async | MongoDB operations |
| MongoDB | Product database |
| Pydantic v2 | Schema validation |
| Pydantic Settings | Environment configuration |
| HTTPX | External service communication |
| Pytest | Automated testing |
| Pytest-asyncio | Async testing |
| Ruff | Code quality |

---

# 3. Product Service Architecture

We will follow a layered architecture.

```text
Client
  |
  v
API Gateway
  |
  v
Product Service
  |
  v
API Routes
  |
  v
Service Layer
  |
  v
Repository Layer
  |
  v
MongoDB
```

### Layer responsibilities

| Layer | Responsibility |
|---|---|
| Routes | HTTP endpoints and request handling |
| Schemas | Request and response validation |
| Services | Business rules and application logic |
| Repositories | MongoDB queries and operations |
| Models | Document representation and database constants |
| Core | Configuration, errors and shared service utilities |
| Database | Connection management and indexes |

### Request flow

Example: Creating a product.

1. Client sends a POST request.
2. FastAPI validates the request using Pydantic.
3. Route calls the Product Service layer.
4. Service layer applies business rules.
5. Repository inserts the product document.
6. MongoDB returns the inserted identifier.
7. Service layer prepares the response.
8. API returns HTTP 201 Created.

---

# 4. Database Design

Database name:

```text
shopsphere_products
```

We will initially create the following collections:

```text
shopsphere_products
│
├── products
├── categories
└── brands
```

## 4.1 Products Collection

A product document will contain the following fields:

```json
{
  "_id": "ObjectId",
  "name": "Apple iPhone 17",
  "slug": "apple-iphone-17",
  "description": "Latest Apple smartphone",
  "short_description": "Apple iPhone with advanced features",

  "sku": "APL-IP17-001",

  "brand_id": "ObjectId",
  "category_ids": ["ObjectId"],

  "images": [
    {
      "url": "https://cdn.example.com/iphone-front.jpg",
      "alt": "iPhone front view",
      "is_primary": true,
      "position": 1
    }
  ],

  "attributes": {
    "manufacturer": "Apple",
    "operating_system": "iOS"
  },

  "variants": [
    {
      "variant_id": "ObjectId",
      "sku": "APL-IP17-256-BLK",
      "name": "256GB Black",
      "attributes": {
        "storage": "256GB",
        "color": "Black"
      },
      "price": {
        "currency": "INR",
        "amount": 79999
      },
      "is_active": true
    }
  ],

  "price": {
    "currency": "INR",
    "amount": 79999
  },

  "status": "draft",

  "seo": {
    "title": "Apple iPhone 17",
    "description": "Buy Apple iPhone 17 online"
  },

  "created_at": "UTC datetime",
  "updated_at": "UTC datetime",
  "published_at": null
}
```

*The JSON is a conceptual schema. We will implement actual MongoDB ObjectIds, BSON-compatible dates, and appropriate Pydantic models.*

### Field explanations

| Field | Purpose |
|---|---|
| _id | MongoDB document identifier |
| name | Product name |
| slug | SEO-friendly unique URL identifier |
| description | Full product description |
| sku | Product stock keeping unit |
| brand_id | Reference to brand |
| category_ids | References to categories |
| images | Product image metadata |
| attributes | Product specifications |
| variants | Size, color, storage variations |
| price | Default product price |
| status | Draft, active, archived |
| seo | Search engine metadata |
| created_at | Creation timestamp |
| updated_at | Last update timestamp |
| published_at | Publication timestamp |

### Important pricing decision

All monetary values will use integer minor units.

For INR, ₹799.99 is stored as `79999` paise.

This avoids floating-point precision problems.

### Product variants

A product can have multiple variants.

Example:

```text
T-Shirt
  |
  ├── Small / Red
  ├── Medium / Red
  ├── Large / Red
  ├── Small / Black
  └── Medium / Black
```

Each variant can have its own SKU, price, and attributes.

Inventory quantities will be maintained separately by Inventory Service.

---

## 4.2 Categories Collection

Example document:

```json
{
  "_id": "ObjectId",
  "name": "Electronics",
  "slug": "electronics",
  "description": "Electronic products",
  "parent_id": null,
  "is_active": true,
  "created_at": "UTC datetime",
  "updated_at": "UTC datetime"
}
```

We will support hierarchical categories.

Example:

```text
Electronics
  |
  ├── Mobiles
  |     ├── Smartphones
  |     └── Feature Phones
  |
  ├── Computers
  |     ├── Laptops
  |     └── Desktops
  |
  └── Accessories
```

The `parent_id` field will support nested categories.

Products can belong to multiple categories through `category_ids`.

---

## 4.3 Brands Collection

Example document:

```json
{
  "_id": "ObjectId",
  "name": "Apple",
  "slug": "apple",
  "description": "Technology company",
  "logo_url": "https://cdn.example.com/apple-logo.png",
  "is_active": true,
  "created_at": "UTC datetime",
  "updated_at": "UTC datetime"
}
```

---

# 5. Product Status Lifecycle

We will initially support three product statuses:

| Status | Meaning |
|---|---|
| draft | Product is not publicly visible |
| active | Product is published and visible |
| archived | Product is no longer available for normal browsing |

Lifecycle:

```text
Draft
  |
  | Publish
  v
Active
  |
  | Archive
  v
Archived
```

Business rules:

- Draft products cannot appear in public product listings.
- Only active products are publicly accessible.
- Archived products are excluded from normal listings.
- Only authorized users can publish or archive products.

Authorization will eventually be integrated through Auth Service and API Gateway.

---

# 6. API Design

Base URL:

```text
/api/v1
```

## 6.1 Product APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | /products | Create product |
| GET | /products | List products |
| GET | /products/{id} | Get product by ID |
| GET | /products/slug/{slug} | Get product by slug |
| PATCH | /products/{id} | Partially update product |
| DELETE | /products/{id} | Archive product |
| POST | /products/{id}/publish | Publish product |
| POST | /products/{id}/variants | Add product variant |
| PATCH | /products/{id}/variants/{variant_id} | Update variant |
| DELETE | /products/{id}/variants/{variant_id} | Deactivate variant |

## 6.2 Category APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | /categories | Create category |
| GET | /categories | List categories |
| GET | /categories/{id} | Get category |
| PATCH | /categories/{id} | Update category |
| DELETE | /categories/{id} | Deactivate category |

## 6.3 Brand APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | /brands | Create brand |
| GET | /brands | List brands |
| GET | /brands/{id} | Get brand |
| PATCH | /brands/{id} | Update brand |
| DELETE | /brands/{id} | Deactivate brand |

## 6.4 Health APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | /health/live | Application liveness |
| GET | /health/ready | Application and database readiness |

---

# 7. Product Listing, Filtering and Pagination

This is one of the most important features of an e-commerce Product Service.

Endpoint:

```http
GET /api/v1/products
```

Supported query parameters:

| Parameter | Example | Purpose |
|---|---|---|
| page | 1 | Page number |
| limit | 20 | Records per page |
| search | iphone | Search product name |
| category_id | category_id | Filter by category |
| brand_id | brand_id | Filter by brand |
| min_price | 10000 | Minimum price in minor units |
| max_price | 100000 | Maximum price in minor units |
| status | active | Product status |
| sort_by | price | Sorting field |
| sort_order | asc | Ascending or descending |

Example:

```http
GET /api/v1/products?page=1&limit=20&category_id=123&min_price=10000&max_price=100000&sort_by=price&sort_order=asc
```

Example response:

```json
{
  "success": true,
  "data": [
    {
      "id": "product_id",
      "name": "Apple iPhone 17",
      "slug": "apple-iphone-17",
      "price": {
        "currency": "INR",
        "amount": 79999
      }
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total_items": 125,
    "total_pages": 7
  }
}
```

### Pagination strategy

Initially, implement offset-based pagination using `page` and `limit`.

Later, introduce cursor-based pagination for large datasets and more efficient browsing.

### Search strategy

Initially, implement basic MongoDB text search or carefully defined indexed prefix search.

Later, use Search Service with Elasticsearch or OpenSearch for advanced full-text search, relevance scoring, and faceted filtering.

---

# 8. MongoDB Index Strategy

Indexes will be created during service startup or a dedicated database initialization step.

| Collection | Index | Purpose |
|---|---|---|
| products | slug (unique) | Unique product URLs |
| products | sku (unique) | Unique product SKU |
| products | status + created_at | Product listing |
| products | category_ids | Category filtering |
| products | brand_id | Brand filtering |
| products | price.amount | Price filtering |
| products | name (text) | Basic text search |
| categories | slug (unique) | Unique category URLs |
| categories | parent_id | Hierarchy lookup |
| brands | slug (unique) | Unique brand URLs |

Important considerations:

- Indexes should match actual query patterns.
- Compound indexes may be preferable for common combinations.
- MongoDB index usage will be verified using `explain()`.
- Avoid creating unnecessary indexes because they increase write overhead.
- SKU uniqueness must also be considered for variant SKUs.

---

# 9. Validation and Business Rules

Product creation:

- Product name is required.
- Product name must have a reasonable length.
- SKU must be unique.
- Slug must be unique.
- At least one category is required.
- Category and brand references must exist and be active.
- Price must be a non-negative integer.
- Currency must be supported.
- Product images must have valid URLs.
- Variant SKUs must be unique.
- Variant attributes must be valid.

Product updates:

- Only allowed fields can be modified.
- Immutable fields must not be changed.
- Updated timestamp must be refreshed.
- Archived products must not be published without an explicit restoration flow.

Deletion:

- Prefer soft deletion or archiving.
- Do not physically delete products that may be referenced by historical orders.
- Preserve order history independently in Order Service.

---

# 10. Error Handling

We will implement consistent API error responses.

Example:

```json
{
  "success": false,
  "error": {
    "code": "PRODUCT_NOT_FOUND",
    "message": "Product does not exist"
  }
}
```

Expected HTTP status codes:

| Status | Usage |
|---|---|
| 200 | Successful retrieval or update |
| 201 | Product created |
| 204 | Successful deletion or deactivation with no response body |
| 400 | Invalid business request |
| 401 | Unauthenticated request |
| 403 | Insufficient permissions |
| 404 | Resource not found |
| 409 | Duplicate SKU or slug |
| 422 | Schema validation failure |
| 500 | Unexpected server error |
| 503 | Dependency unavailable |

We will use custom exceptions and centralized exception handlers.

---

# 11. Security and Authorization

Initially, APIs can be developed locally.

For production:

- Integrate authentication through Auth Service.
- Validate JWT tokens at the gateway or trusted authentication middleware.
- Apply role-based access control.
- Only authorized administrators or sellers can create and modify products.
- Public users can retrieve published products.
- Validate and sanitize user-provided content.
- Restrict image upload and external URL handling.
- Never expose internal MongoDB identifiers or database details unnecessarily.

---

# 12. Testing Strategy

We will use Pytest and Pytest-asyncio.

### Unit Tests

- Product schema validation.
- Price validation.
- Slug generation.
- Product business rules.
- Status transitions.
- Variant validation.

### Integration Tests

- MongoDB connection.
- Product creation.
- Product retrieval.
- Product updates.
- Product archiving.
- Duplicate SKU handling.
- Duplicate slug handling.
- Filtering and pagination.
- Category and brand validation.

### API Tests

- Correct HTTP status codes.
- Request validation.
- Response structure.
- Invalid ObjectId handling.
- Missing product handling.
- Authorization behavior.

Use a separate test database or isolated test MongoDB instance. Never run destructive tests against development or production data.

---

# 13. Observability and Reliability

We will implement:

- Structured application logs.
- Request IDs and correlation IDs.
- Request duration logging.
- Database connection health checks.
- Consistent error logging.
- Graceful application shutdown.
- HTTP request timeouts for external service calls.

Later enhancements:

- OpenTelemetry distributed tracing.
- Prometheus metrics.
- Grafana dashboards.
- Centralized log aggregation.

---

# 14. Folder Structure

The Product Service will follow this structure:

```text
product-service/
│
├── app/
│   │
│   ├── api/
│   │   └── v1/
│   │       ├── routes/
│   │       │   ├── product_routes.py
│   │       │   ├── category_routes.py
│   │       │   ├── brand_routes.py
│   │       │   └── health_routes.py
│   │       │
│   │       └── router.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── exceptions.py
│   │   ├── logging.py
│   │   └── constants.py
│   │
│   ├── database/
│   │   ├── connection.py
│   │   └── indexes.py
│   │
│   ├── models/
│   │   ├── product.py
│   │   ├── category.py
│   │   └── brand.py
│   │
│   ├── schemas/
│   │   ├── product.py
│   │   ├── category.py
│   │   ├── brand.py
│   │   └── common.py
│   │
│   ├── repositories/
│   │   ├── product_repository.py
│   │   ├── category_repository.py
│   │   └── brand_repository.py
│   │
│   ├── services/
│   │   ├── product_service.py
│   │   ├── category_service.py
│   │   └── brand_service.py
│   │
│   ├── utils/
│   │   ├── slug.py
│   │   └── pagination.py
│   │
│   └── main.py
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── conftest.py
│
├── .env.example
├── requirements.txt
└── Dockerfile
```

---

# 15. Environment Configuration

File: `.env.example`

```env
APP_NAME=ShopSphere Product Service
APP_ENV=development
APP_DEBUG=true

HOST=127.0.0.1
PORT=8001

MONGODB_URL=mongodb://localhost:27017
MONGODB_DATABASE=shopsphere_products

API_V1_PREFIX=/api/v1
```

Never commit the actual `.env` file.

---

# 16. Implementation Milestones

We will implement the Product Service in the following order.

## Milestone 1 – Application Foundation

- [ ] Create Product Service folder structure.
- [ ] Configure Pydantic Settings.
- [ ] Create FastAPI application.
- [ ] Implement lifespan events.
- [ ] Configure MongoDB AsyncMongoClient.
- [ ] Add health endpoints.
- [ ] Verify database connectivity.

## Milestone 2 – Product Database Layer

- [ ] Design product document.
- [ ] Implement database collection access.
- [ ] Create MongoDB indexes.
- [ ] Implement product repository.
- [ ] Implement ObjectId serialization.

## Milestone 3 – Product CRUD APIs

- [ ] Create product schemas.
- [ ] Implement product creation.
- [ ] Implement product listing.
- [ ] Implement product retrieval.
- [ ] Implement product update.
- [ ] Implement product archiving.
- [ ] Add validation and error handling.

## Milestone 4 – Advanced Product Features

- [ ] Product variants.
- [ ] Categories.
- [ ] Brands.
- [ ] Product attributes.
- [ ] Product image metadata.
- [ ] Product publication lifecycle.

## Milestone 5 – Listing and Performance

- [ ] Pagination.
- [ ] Filtering.
- [ ] Sorting.
- [ ] Search.
- [ ] Query optimization.
- [ ] Index verification.

## Milestone 6 – Testing and Quality

- [ ] Unit tests.
- [ ] Integration tests.
- [ ] API tests.
- [ ] Error handling tests.
- [ ] Ruff linting and formatting.
- [ ] API documentation review.

## Milestone 7 – Production Readiness

- [ ] Authentication integration.
- [ ] Authorization.
- [ ] Structured logging.
- [ ] Request tracing.
- [ ] Performance checks.
- [ ] Docker configuration.
- [ ] Deployment preparation.

---

# 17. Definition of Done

The initial Product Service milestone will be considered complete when:

1. FastAPI application starts successfully.
2. MongoDB connection is established asynchronously.
3. Health endpoints report correct service and database status.
4. Product CRUD APIs work correctly.
5. Product data is persisted in MongoDB.
6. Validation and duplicate handling work correctly.
7. Filtering, sorting, and pagination work.
8. Unit and integration tests pass.
9. API documentation is available through Swagger UI.
10. No service accesses another service's database directly.

---

# 18. Future Enhancements

These are deliberately excluded from the first implementation:

- Multiple sellers and seller-specific product catalogs.
- Product approval workflows.
- Product import/export.
- Bulk product updates.
- Product recommendation engine.
- Advanced search with OpenSearch.
- CDN-based image delivery.
- Product change events through RabbitMQ.
- Product catalog analytics.
- Multi-currency support.

---

**Final Architecture Principle**

Product Service owns product catalog data and exposes APIs to other services. Inventory, orders, payments, and customer information remain independently owned by their respective microservices.

This separation keeps ShopSphere modular, scalable, and independently maintainable.