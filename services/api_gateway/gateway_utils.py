import os
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
import httpx
from jose import jwt, JWTError

JWT_SECRET    = os.environ.get("JWT_SECRET_KEY", "super_secret_jwt_key_shopsphere_2024")
JWT_ALGORITHM = "HS256"

def extract_token(request: Request) -> str | None:
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        return auth.split(" ", 1)[1]
    return None

def verify_jwt(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {e}")

async def proxy(
    request: Request,
    target_url: str,
    method: str = None,
    extra_headers: dict = None
) -> JSONResponse:
    """Generic reverse-proxy helper that forwards requests downstream."""
    client: httpx.AsyncClient = request.app.state.http
    method = method or request.method

    try:
        body = await request.body()
    except Exception:
        body = b""

    headers = dict(request.headers)
    headers.pop("host", None)
    if extra_headers:
        headers.update(extra_headers)

    try:
        resp = await client.request(
            method=method,
            url=target_url,
            content=body,
            headers=headers,
            params=dict(request.query_params),
        )
        try:
            data = resp.json()
        except Exception:
            data = {"raw": resp.text}
        return JSONResponse(content=data, status_code=resp.status_code)
    except httpx.ConnectError:
        return JSONResponse({"error": "Service unavailable"}, status_code=503)
    except httpx.TimeoutException:
        return JSONResponse({"error": "Service timeout"}, status_code=504)
