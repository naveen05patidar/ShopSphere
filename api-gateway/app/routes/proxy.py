import httpx

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import Response


from app.core.config import settings
from app.services.proxy_service import forward_request
from app.utils.headers import (
    filter_request_headers,
    filter_response_headers,
)

router = APIRouter()

# methods=["GET", "POST", "PUT", "PATCH", "DELETE"],

@router.api_route(
    "/products",
    methods=["GET"],
    include_in_schema=True,
)
async def proxy_product(request: Request):
    client = request.app.state.http_client
    base_url = settings.PRODUCT_SERVICE_URL
    method = request.method
    params = request.query_params
    body = await request.body()

    headers = filter_request_headers(request=request)

    try:
        response = await forward_request(
            client=client,
            base_url=base_url,
            path=request.url.path,
            method=method,
            params=params,
            body=body,
            headers=headers,
        )
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Product Service is unavailable")

    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Product Service timeout")

    response_headers = filter_response_headers(response=response)

    return Response(
        content=response.content,
        status_code=response.status_code,
        headers=response_headers,
    )


@router.api_route(
    "/products/{path:path}",
    methods=["GET"],
    include_in_schema=True,
)
async def proxy_product_details(path: str, request: Request):
    client = request.app.state.http_client
    base_url = settings.PRODUCT_SERVICE_URL
    method = request.method
    params = request.query_params
    body = await request.body()

    headers = filter_request_headers(request=request)

    try:
        response = await forward_request(
            client=client,
            base_url=base_url,
            path=request.url.path,
            method=method,
            params=params,
            body=body,
            headers=headers,
        )
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Product Service is unavailable")

    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Product Service timeout")

    response_headers = filter_response_headers(response=response)

    return Response(
        content=response.content,
        status_code=response.status_code,
        headers=response_headers,
    )


@router.api_route(
    "/orders",
    methods=["GET"],
    include_in_schema=True,
)
async def proxy_orders(request: Request):
    client = request.app.state.http_client
    base_url = settings.ORDER_SERVICE_URL
    method = request.method
    params = request.query_params
    body = await request.body()

    headers = filter_request_headers(request=request)

    try:
        response = await forward_request(
            client=client,
            base_url=base_url,
            path=request.url.path,
            method=method,
            params=params,
            body=body,
            headers=headers,
        )
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Order Service is unavailable")

    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Order Service timeout")

    response_headers = filter_response_headers(response=response)

    return Response(
        content=response.content,
        status_code=response.status_code,
        headers=response_headers,
    )


@router.api_route(
    "/orders/{path:path}",
    methods=["GET"],
    include_in_schema=True,
)
async def proxy_order_details(path: str, request: Request):
    client = request.app.state.http_client
    base_url = settings.ORDER_SERVICE_URL
    method = request.method
    params = request.query_params
    body = await request.body()

    headers = filter_request_headers(request=request)

    try:
        response = await forward_request(
            client=client,
            base_url=base_url,
            path=request.url.path,
            method=method,
            params=params,
            body=body,
            headers=headers,
        )
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Order Service is unavailable")

    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Order Service timeout")

    response_headers = filter_response_headers(response=response)

    return Response(
        content=response.content,
        status_code=response.status_code,
        headers=response_headers,
    )
