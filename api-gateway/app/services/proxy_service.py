import httpx


async def forward_request(
    client: httpx.AsyncClient,
    base_url: str,
    path: str,
    method: str,
    params: dict | None = None,
    headers: dict | None = None,
    body: bytes | None = None,
) -> httpx.Response:
    """
    Forward incoming HTTP requests to downstream microservices.
    """
     
    url = f"{base_url.rstrip('/')}/{path.lstrip('/')}"

    try:
        response = await client.request(
            method=method,
            url=url,
            params=params,
            headers=headers,
            content=body,
        )

        return response

    except httpx.TimeoutException as exc:
        raise httpx.TimeoutException("Downstream service request timed out") from exc

    except httpx.ReadError as exc:
        raise httpx.ReadError(
            "Unable to connect to downstream service",
            request=exc.request,
        ) from exc
