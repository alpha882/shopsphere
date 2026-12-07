from fastapi import FastAPI, Request, Response
import httpx
from config import settings

app = FastAPI(title="E-commerce API Gateway")

ROUTES = {
    "users": settings.USER_SERVICE_URL,
    "products": settings.PRODUCT_SERVICE_URL,
    "orders": settings.ORDER_SERVICE_URL,
    "payments": settings.PAYMENT_SERVICE_URL,
}

@app.api_route("/{service}/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
@app.api_route("/{service}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy(service: str, request: Request, path: str = ""):
    base = ROUTES.get(service)
    if not base:
        return Response(content='{"detail":"Unknown service"}', status_code=404, media_type="application/json")
    url = f"{base}/{service}" + (f"/{path}" if path else "")
    headers = {k: v for k, v in request.headers.items() if k.lower() not in {"host", "content-length", "connection"}}
    async with httpx.AsyncClient(timeout=30.0) as client:
        upstream = await client.request(
            request.method, url, params=request.query_params, content=await request.body(), headers=headers
        )
    excluded = {"content-encoding", "transfer-encoding", "connection", "content-length"}
    response_headers = {k: v for k, v in upstream.headers.items() if k.lower() not in excluded}
    return Response(upstream.content, status_code=upstream.status_code, headers=response_headers)
