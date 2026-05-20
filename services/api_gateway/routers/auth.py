from fastapi import APIRouter, Request
from gateway_utils import proxy

router = APIRouter()

@router.post("/register")
async def register(request: Request):
    url = f"{request.app.state.services['auth']}/api/auth/register"
    return await proxy(request, url)

@router.post("/login")
async def login(request: Request):
    url = f"{request.app.state.services['auth']}/api/auth/login"
    return await proxy(request, url)

@router.get("/verify")
async def verify(request: Request):
    url = f"{request.app.state.services['auth']}/api/auth/verify"
    return await proxy(request, url)

@router.post("/logout")
async def logout(request: Request):
    url = f"{request.app.state.services['auth']}/api/auth/logout"
    return await proxy(request, url)

@router.get("/profile")
async def profile(request: Request):
    url = f"{request.app.state.services['auth']}/api/users/profile"
    return await proxy(request, url)
