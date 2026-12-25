# ShopSphere API Gateway --- Product & Engineering Documentation

> **Purpose:** This document is the working reference for the ShopSphere
> API Gateway. It records the gateway's responsibility, architecture,
> configuration, file-by-file implementation, request lifecycle, error
> handling, and known follow-up work so that a developer can understand
> the flow without reopening every source file.
>
> **Documentation status:** Prepared from the implementation and code
> snippets discussed during development. Where the final repository
> state has not been independently inspected, the document explicitly
> marks an item as **verify in repository** rather than claiming it is
> complete.

------------------------------------------------------------------------

## 1. Overview

ShopSphere is being developed as a microservices-based e-commerce
backend. The API Gateway is the single HTTP entry point for frontend
clients. It receives incoming requests, selects the downstream service,
forwards the request, and returns the downstream response.

The first gateway integrations are:

-   **Product Service** --- catalog and product-related endpoints.
-   **Order Service** --- order-related endpoints.

The gateway is an HTTP reverse proxy. It should not own product or order
business logic, and it should not directly access service databases.

### Primary responsibilities

1.  Expose stable client-facing API routes.
2.  Route product requests to Product Service.
3.  Route order requests to Order Service.
4.  Preserve the HTTP method, path, query parameters, request body, and
    relevant headers.
5.  Return the downstream status code, response body, and safe response
    headers.
6.  Translate gateway-to-service transport failures into appropriate
    gateway errors.
7.  Manage a shared asynchronous HTTP client for connection reuse.
8.  Apply cross-origin resource sharing (CORS) policy.
9.  Provide basic health endpoints.

### Out of scope for the initial gateway

-   Product, order, payment, or inventory business rules.
-   Direct MongoDB access.
-   Authentication/authorization enforcement (to be added in a later
    phase).
-   Rate limiting, request quotas, caching, circuit breakers, retries,
    and distributed tracing (future enhancements).
-   Message-broker communication.

------------------------------------------------------------------------

## 2. Technology Stack

  Technology          Purpose
  ------------------- -----------------------------------------------
  Python 3.14.4       Runtime
  FastAPI             Gateway HTTP application and routing
  Uvicorn             ASGI application server
  HTTPX               Asynchronous HTTP client for downstream calls
  Pydantic Settings   Environment-based application configuration
  python-dotenv       `.env` file loading support
  pytest              Automated testing
  pytest-asyncio      Async test support
  Ruff                Linting and code-quality checks

The gateway uses `httpx.AsyncClient` so that requests to downstream
services are non-blocking and the same client can reuse connections
across requests.

------------------------------------------------------------------------

## 3. High-Level Architecture

``` text
Frontend / API Client
        |
        | HTTP request
        v
+------------------------+
|     API Gateway        |
|      FastAPI           |
|                        |
|  CORS Middleware       |
|  Proxy Routes          |
|  Proxy Service         |
|  Shared HTTPX Client   |
+------------------------+
        |
        +--------------------------+
        |                          |
        | Product routes           | Order routes
        v                          v
+-------------------+      +-------------------+
|  Product Service  |      |   Order Service   |
|   FastAPI         |      |    FastAPI        |
|   Port 8001       |      |    Port 8002      |
+-------------------+      +-------------------+
```

### Local development URLs

  Application       Base URL
  ----------------- -------------------------
  API Gateway       `http://127.0.0.1:8000`
  Product Service   `http://127.0.0.1:8001`
  Order Service     `http://127.0.0.1:8002`

These values are local-development defaults. Actual values must come
from the active `.env` file.

------------------------------------------------------------------------

## 4. Project File Map

The gateway files discussed so far have the following responsibilities:

``` text
api-gateway/
├── app/
│   ├── core/
│   │   └── config.py
│   ├── routes/
│   │   └── proxy.py
│   ├── services/
│   │   └── proxy_service.py
│   └── main.py
├── .env
├── .env.example
└── requirements.txt
```

> If the repository contains additional files, update this tree to match
> the actual repository. Do not create duplicate files just to match
> this documentation.

### File responsibility summary

  -----------------------------------------------------------------------
  File                                Responsibility
  ----------------------------------- -----------------------------------
  `app/core/config.py`                Reads and validates environment
                                      configuration.

  `app/main.py`                       Creates the FastAPI app, manages
                                      application lifespan, creates the
                                      shared HTTPX client, installs
                                      middleware, and exposes health
                                      routes.

  `app/services/proxy_service.py`     Performs the generic asynchronous
                                      HTTP forwarding operation.

  `app/routes/proxy.py`               Defines client-facing product/order
                                      proxy routes, prepares request
                                      data, calls the proxy service,
                                      filters headers, and builds the
                                      gateway response.

  `.env`                              Holds local runtime configuration
                                      and service URLs. Must not be
                                      committed.

  `.env.example`                      Documents required environment
                                      variables with safe example values.

  `requirements.txt`                  Declares runtime dependencies for
                                      the gateway.
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 5. Configuration --- `app/core/config.py`

### Responsibility

The configuration module centralizes application settings. Other modules
import the settings object instead of reading environment variables
directly.

The settings class is based on Pydantic Settings. This gives us:

-   Environment-variable loading.
-   Type conversion, such as text to `bool`, `int`, and `float`.
-   Centralized validation.
-   `.env` file support.
-   A single settings object for the application.

### Configuration fields

  -----------------------------------------------------------------------------------------------
  Variable                Type / meaning          Example
  ----------------------- ----------------------- -----------------------------------------------
  `APP_NAME`              Application display     `ShopSphere API Gateway`
                          name                    

  `APP_ENV`               Runtime environment     `development`

  `DEBUG`                 FastAPI debug flag      `true`

  `HOST`                  Local server host       `127.0.0.1`

  `PORT`                  Gateway port            `8000`

  `PRODUCT_SERVICE_URL`   Product Service base    `http://127.0.0.1:8001`
                          URL                     

  `ORDER_SERVICE_URL`     Order Service base URL  `http://127.0.0.1:8002`

  `HTTP_TIMEOUT`          Downstream HTTP timeout `10.0`

  `CORS_ORIGINS`          Allowed browser origins `http://localhost:3000,http://127.0.0.1:3000`
  -----------------------------------------------------------------------------------------------

### Important configuration notes

-   `CORS_ORIGINS` should be parsed into `list[str]`, not left as one
    comma-separated string.
-   `HTTP_TIMEOUT` should be a numeric value (for example, `float`)
    because HTTPX accepts numeric timeout values.
-   Service base URLs should not contain a duplicated API route prefix
    if the proxy forwards the complete incoming path.
-   Secrets and environment-specific values belong in `.env`, not source
    code.
-   `.env` should be ignored by Git. `.env.example` should be committed.

### Example `.env`

``` dotenv
APP_NAME=ShopSphere API Gateway
APP_ENV=development
DEBUG=true

HOST=127.0.0.1
PORT=8000

PRODUCT_SERVICE_URL=http://127.0.0.1:8001
ORDER_SERVICE_URL=http://127.0.0.1:8002

HTTP_TIMEOUT=10.0
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

Do not copy real credentials or secrets into this documentation.

------------------------------------------------------------------------

## 6. Application Bootstrap --- `app/main.py`

### Responsibility

`main.py` is the composition root of the gateway. It creates the FastAPI
application and wires together application-wide infrastructure.

The implementation discussed so far includes:

1.  Importing FastAPI and `CORSMiddleware`.
2.  Importing the central settings object.
3.  Defining an asynchronous lifespan context manager.
4.  Creating one shared `httpx.AsyncClient` during application startup.
5.  Storing the client on `app.state.http_client`.
6.  Closing the client during application shutdown.
7.  Creating the FastAPI instance using configured title/debug settings.
8.  Registering CORS middleware.
9.  Exposing `/` and `/health` endpoints.

### Why use FastAPI lifespan?

The HTTP client is an application-level resource. Creating a new HTTP
client for every incoming request would repeatedly create connection
pools and reduce connection reuse.

Instead:

-   Startup: create one `httpx.AsyncClient`.
-   During requests: access it using `request.app.state.http_client`.
-   Shutdown: close it to release sockets and connection-pool resources.

Use `try/finally` around the lifespan `yield` so cleanup happens even if
application shutdown follows an exception.

Conceptual lifecycle:

``` text
Application starts
       |
       v
Create httpx.AsyncClient
       |
       v
Store on app.state.http_client
       |
       v
Serve incoming requests
       |
       v
Application shutdown
       |
       v
Close shared HTTP client
```

### CORS configuration

The CORS middleware controls which browser origins may call the gateway.

Current intended configuration:

-   `allow_origins=settings.CORS_ORIGINS`
-   `allow_credentials=True`
-   `allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"]`
-   `allow_headers=["*"]`

For production, use an explicit trusted-origin list. Do not combine
wildcard origins with credentialed requests.

### Health endpoints

  -----------------------------------------------------------------------
  Endpoint                            Purpose
  ----------------------------------- -----------------------------------
  `GET /`                             Basic application response
                                      confirming the app is responding.

  `GET /health`                       Basic liveness response, currently
                                      returning a healthy status.
  -----------------------------------------------------------------------

**Important distinction:** the current `/health` endpoint is a basic
liveness check. It does not prove that Product Service, Order Service,
or MongoDB are healthy. A separate readiness/dependency check can be
introduced later if required.

### Router registration

The proxy router must be registered with the FastAPI application using
`app.include_router(...)`.

**Verify in repository:** confirm that `app/main.py` imports and
includes the proxy router. The code snippets reviewed earlier had not
yet established the final router-registration state.

------------------------------------------------------------------------

## 7. Generic Forwarding --- `app/services/proxy_service.py`

### Responsibility

This module performs the actual outbound HTTP request. It is
intentionally generic and should not contain Product Service or Order
Service business rules.

The forwarding function accepts:

-   `client`: the shared `httpx.AsyncClient`.
-   `base_url`: downstream service base URL.
-   `path`: incoming request path to forward.
-   `method`: incoming HTTP method.
-   `params`: query parameters.
-   `headers`: request headers that are safe to forward.
-   `content`: raw request body bytes.

It then:

1.  Joins the base URL and path safely.
2.  Calls `client.request(...)`.
3.  Passes through the method, query parameters, headers, and raw body.
4.  Returns the `httpx.Response` to the route layer.

### Why keep this separate from routes?

The route layer decides **which service** receives a request and how
gateway-specific errors are represented. The forwarding service handles
**how an HTTP request is sent**.

This separation avoids duplicating HTTPX request code across product and
order routes.

### URL construction

The base URL and path should be joined without duplicate or missing
slashes. For example:

``` text
base_url = http://127.0.0.1:8001
path     = /api/v1/products
target   = http://127.0.0.1:8001/api/v1/products
```

The service base URL should be configured without the route path if the
incoming path already contains `/api/v1/...`.

### Exception behavior

HTTPX may raise transport exceptions, including:

-   `httpx.TimeoutException` --- downstream request exceeded the
    configured timeout.
-   `httpx.RequestError` --- network/connection/transport failure.

The forwarding layer should allow these exceptions to propagate, or wrap
them only when there is a clear architectural reason. The route layer
maps them to gateway HTTP status codes.

Do not call `raise_for_status()` for a transparent proxy unless the
design explicitly requires it. A downstream `400`, `404`, or `500`
response is still a valid HTTP response that the gateway should normally
relay with its original status and body.

------------------------------------------------------------------------

## 8. Proxy Routes --- `app/routes/proxy.py`

### Responsibility

This module exposes gateway endpoints and forwards requests to the
correct downstream service.

The implementation discussed includes:

-   A FastAPI `APIRouter`.
-   Product collection and wildcard routes.
-   Order collection and wildcard routes.
-   Request-header filtering.
-   Response-header filtering.
-   Calls to the generic `forward_request(...)`.
-   Conversion of HTTPX transport failures to gateway `HTTPException`s.
-   Construction of a FastAPI `Response` using the downstream response
    body and status code.

### Route design

The intended public route layout is:

  --------------------------------------------------------------------------------
  Gateway route                    Downstream service      Forwarded path
  -------------------------------- ----------------------- -----------------------
  `/api/v1/products`               Product Service         Same incoming path

  `/api/v1/products/{path:path}`   Product Service         Same incoming path

  `/api/v1/orders`                 Order Service           Same incoming path

  `/api/v1/orders/{path:path}`     Order Service           Same incoming path
  --------------------------------------------------------------------------------

The router should use `APIRouter(prefix="/api/v1")` if the route
declarations themselves are `/products` and `/orders`. Do not add the
same prefix again in `include_router(...)`.

Collection routes are explicitly documented in OpenAPI. Generic wildcard
routes are generally hidden from the schema to avoid presenting a
catch-all proxy route as a fully described endpoint.

### Request lifecycle --- Product Service example

``` text
Client
  |
  | POST /api/v1/products?...
  v
API Gateway
  |
  v
proxy_product(request)
  |
  +--> Read shared client from request.app.state.http_client
  |
  +--> Read PRODUCT_SERVICE_URL from settings
  |
  +--> Read HTTP method
  |
  +--> Read query parameters
  |
  +--> Read raw request body bytes
  |
  +--> Filter hop-by-hop request headers
  |
  v
forward_request(...)
  |
  v
Product Service
  |
  | httpx.Response
  v
Gateway filters response headers
  |
  v
Gateway returns response body + status + safe headers
  |
  v
Client
```

The Order Service route should follow the same lifecycle, using
`ORDER_SERVICE_URL`.

### Accessing the shared client

Routes should reuse the client created in the application lifespan:

``` python
client = request.app.state.http_client
```

This avoids constructing a new HTTPX client for each route call.

### Request data to preserve

A proxy should preserve the relevant parts of the original request:

  Request component   Source
  ------------------- ------------------------------------
  HTTP method         `request.method`
  Path                `request.url.path`
  Query string        `request.query_params`
  Body                `await request.body()`
  Headers             `request.headers`, after filtering

Use the raw body bytes (`content`) rather than parsing and
re-serializing JSON. That allows the gateway to proxy JSON, form data,
and other body formats without knowing their schemas.

### Header filtering

The gateway must not blindly forward hop-by-hop headers. The current
request filter excludes the standard headers:

-   `host`
-   `connection`
-   `content-length`
-   `transfer-encoding`
-   `keep-alive`
-   `upgrade`
-   `proxy-authenticate`
-   `proxy-authorization`
-   `te`
-   `trailer`

The response filter excludes headers such as:

-   `content-encoding`
-   `content-length`
-   `transfer-encoding`
-   `connection`

Why remove response `content-encoding` and `content-length` in this
implementation? HTTPX may transparently decode a compressed response
body. If the gateway then sends the decoded body with the original
compressed length/encoding metadata, the response can become
inconsistent. FastAPI/Starlette can generate the appropriate content
length for the response body it sends.

### Important production hardening for headers

The current dictionary-comprehension approach is a reasonable first
implementation, but it has limitations:

1.  **Duplicate headers:** converting headers into a dictionary can lose
    repeated values, especially multiple `Set-Cookie` headers.
2.  **Connection-nominated headers:** the `Connection` header can name
    additional hop-by-hop headers. A robust proxy should parse its value
    and remove those named headers too.
3.  **Header allow/deny policy:** review which client headers are
    allowed to reach internal services. Do not forward untrusted
    internal routing or infrastructure headers without a deliberate
    policy.
4.  **Response headers:** preserve repeated response headers when
    required by the application.

These are follow-up hardening tasks; do not assume they are already
implemented.

### Gateway error mapping

The route should catch timeout before the general request error because
`httpx.TimeoutException` is a subclass of `httpx.RequestError`.

  Failure                                 Gateway response
  --------------------------------------- ------------------------
  Downstream timeout                      `504 Gateway Timeout`
  Downstream connection/transport error   `502 Bad Gateway`
  Downstream returns `400`                Relay downstream `400`
  Downstream returns `404`                Relay downstream `404`
  Downstream returns `500`                Relay downstream `500`

Do not catch `RequestError` before `TimeoutException`, or the timeout
branch will be unreachable.

Use generic public error details. Avoid leaking internal hostnames,
stack traces, or connection details to API clients. Log detailed
diagnostics on the server side when logging is added.

### Important parameter name

The forwarding function discussed uses `content` for the request body.
The route must call it with:

``` python
content=body
```

Do not use `body=body` unless the forwarding function signature is
deliberately changed to accept a `body` parameter.

------------------------------------------------------------------------

## 9. Environment and Dependency Setup

### Runtime dependencies

The gateway's runtime dependency list should include the packages it
imports directly:

-   `fastapi`
-   `uvicorn[standard]`
-   `httpx`
-   `pydantic-settings`
-   `python-dotenv`

Development tools are managed separately at the monorepo level:

-   `pytest`
-   `pytest-asyncio`
-   `ruff`

**Verify in repository:** check the current
`api-gateway/requirements.txt` and lock file for the exact pinned
versions. Avoid treating a package version from an earlier installation
log as the final dependency pin.

### Starting the gateway locally

Run the command from inside the `api-gateway` directory so that `app` is
importable as a top-level Python package:

``` bash
cd api-gateway
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

If running from a different working directory, configure the Python
import path deliberately rather than randomly changing application
imports.

The gateway alone is not enough to complete a proxy request. The
corresponding downstream service must also be running at its configured
URL.

------------------------------------------------------------------------

## 10. Example Request Flow

Assume the gateway is running on port `8000` and Product Service is
running on port `8001`.

Client request:

``` http
GET /api/v1/products?limit=10&skip=0 HTTP/1.1
Host: 127.0.0.1:8000
Accept: application/json
```

Expected routing:

``` text
Gateway receives:
http://127.0.0.1:8000/api/v1/products?limit=10&skip=0

Gateway forwards to:
http://127.0.0.1:8001/api/v1/products?limit=10&skip=0
```

The gateway returns the downstream response to the client. It should not
reshape the product payload or apply product-specific validation.

------------------------------------------------------------------------

## 11. Design Decisions and Rationale

  -----------------------------------------------------------------------
  Decision                            Reason
  ----------------------------------- -----------------------------------
  FastAPI for gateway                 Async-friendly API framework with
                                      routing and middleware support.

  Shared `httpx.AsyncClient`          Connection pooling and reuse across
                                      incoming requests.

  Lifespan for client lifecycle       Centralized startup and shutdown
                                      resource management.

  Separate proxy service              Keeps HTTP forwarding reusable and
                                      route handlers focused.

  Separate product/order routes       Makes service selection explicit
                                      and easy to extend.

  Raw request body forwarding         Keeps the gateway payload-agnostic.

  Query parameter forwarding          Preserves filtering and pagination
                                      parameters.

  Header filtering                    Prevents forwarding hop-by-hop
                                      transport headers.

  Relay downstream status codes       Preserves service-level HTTP
                                      semantics.

  502/504 for transport failures      Distinguishes connection failures
                                      from timeouts.

  Environment-based service URLs      Supports local, test, staging, and
                                      production environments.
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 12. Known Limitations / Follow-up Work

The following list distinguishes current baseline behavior from work
that should be considered before production.

### Must verify or complete

-   [ ] Confirm `proxy.py` has `APIRouter(prefix="/api/v1")`, or that
    the prefix is applied exactly once during router registration.
-   [ ] Confirm `app/main.py` includes the proxy router.
-   [ ] Confirm product and order routes both exist and use their
    corresponding service URL.
-   [ ] Confirm `forward_request` parameter is named `content` and route
    calls use `content=`.
-   [ ] Confirm timeout exception is caught before the general
    `RequestError`.
-   [ ] Confirm the active `.env` is ignored by Git.
-   [ ] Confirm `.env.example` documents the required variables without
    secrets.
-   [ ] Confirm gateway runtime dependencies are declared in its own
    requirements file.

### Recommended engineering improvements

-   [ ] Add structured logging with request/correlation IDs.
-   [ ] Preserve repeated request and response headers where required.
-   [ ] Parse `Connection` header values and remove connection-nominated
    hop-by-hop headers.
-   [ ] Add explicit request-size limits.
-   [ ] Add authentication and authorization integration.
-   [ ] Add rate limiting and abuse protection.
-   [ ] Add a deliberate retry policy only for safe/idempotent requests
    and appropriate failure modes.
-   [ ] Add circuit breaker or bulkhead protection if service
    availability requirements justify it.
-   [ ] Add readiness checks for downstream dependencies, separate from
    liveness.
-   [ ] Add metrics and distributed tracing.
-   [ ] Add unit and integration tests for proxying, error mapping,
    headers, query parameters, and body forwarding.
-   [ ] Configure production CORS origins explicitly.
-   [ ] Review timeout configuration and connection-pool limits under
    expected traffic.

------------------------------------------------------------------------

## 13. Suggested Test Checklist

  -----------------------------------------------------------------------
  Test                                Expected result
  ----------------------------------- -----------------------------------
  `GET /`                             Gateway returns basic application
                                      response.

  `GET /health`                       Gateway returns liveness status.

  Product collection request          Request reaches Product Service.

  Product detail request              Wildcard path is preserved.

  Order collection request            Request reaches Order Service.

  Order detail request                Wildcard path is preserved.

  Query parameters                    Downstream receives the same query
                                      values.

  JSON request body                   Downstream receives the same raw
                                      body.

  HTTP method                         GET/POST/PUT/PATCH/DELETE is
                                      preserved.

  Downstream 404                      Gateway relays 404 and response
                                      body.

  Downstream 500                      Gateway relays 500 and response
                                      body.

  Downstream timeout                  Gateway returns 504.

  Downstream unavailable              Gateway returns 502.

  Hop-by-hop request headers          Excluded before forwarding.

  Repeated response headers           Preserved if the proxy
                                      implementation supports them.

  Shutdown                            Shared HTTPX client is closed.
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 14. Operational Notes

### Startup order for local development

1.  Start MongoDB if required by the downstream services.
2.  Start Product Service.
3.  Start Order Service.
4.  Start API Gateway.
5.  Send client requests to the gateway, not directly to each service
    for normal end-to-end testing.

### Debugging a failed proxy request

Check in this order:

1.  Is the gateway process running?
2.  Is the requested gateway route registered?
3.  Is the correct service URL loaded from `.env`?
4.  Is the downstream service running and listening on the expected
    port?
5.  Does the downstream service expose the same forwarded path?
6.  Did the request time out, or was the connection refused?
7.  Are headers or body handling causing the downstream service to
    reject the request?

Remember: a `502` generally indicates the gateway could not complete the
upstream exchange; a `504` indicates the upstream exchange timed out. A
downstream HTTP `4xx` or `5xx` is not automatically a gateway transport
failure.

------------------------------------------------------------------------

## 15. Change Log

  -----------------------------------------------------------------------
  Stage                               Work recorded
  ----------------------------------- -----------------------------------
  Initial setup                       Gateway project structure and
                                      dependencies prepared.

  Configuration                       Pydantic Settings configuration and
                                      environment variables defined.

  Application bootstrap               FastAPI app, lifespan, shared HTTPX
                                      client, CORS, and basic health
                                      routes implemented/discussed.

  Proxy service                       Generic asynchronous HTTP
                                      forwarding function
                                      implemented/discussed.

  Proxy routes                        Product and Order routing design,
                                      request/response header filtering,
                                      response forwarding, and
                                      transport-error mapping
                                      implemented/discussed.

  Documentation                       This reference document created to
                                      capture architecture, file
                                      responsibilities, request
                                      lifecycle, decisions, and pending
                                      work.
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 16. Quick Reference

**Gateway entry point:** `app/main.py`

**Settings:** `app/core/config.py`

**Proxy route definitions:** `app/routes/proxy.py`

**HTTP forwarding utility:** `app/services/proxy_service.py`

**Shared client:** `request.app.state.http_client`

**Product upstream:** `settings.PRODUCT_SERVICE_URL`

**Order upstream:** `settings.ORDER_SERVICE_URL`

**Timeout mapping:** `504 Gateway Timeout`

**Connection/transport mapping:** `502 Bad Gateway`

**Local gateway URL:** `http://127.0.0.1:8000`

**Start command (from `api-gateway/`):**

``` bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

------------------------------------------------------------------------

## 17. Documentation Maintenance Rule

Whenever a gateway file is added or its behavior changes, update this
document in the same development task.

For each changed file, record:

1.  File path and responsibility.
2.  Public functions/classes and their purpose.
3.  Inputs, outputs, and important side effects.
4.  Request/data flow.
5.  Error handling and edge cases.
6.  Configuration variables or dependencies.
7.  Tests added or changed.
8.  Any known limitations or future work.

This document is an engineering reference, not a substitute for tests.
If the code and this document disagree, the code and its tests represent
the current behavior; update this document to match them.
