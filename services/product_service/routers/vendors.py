from fastapi import APIRouter

router = APIRouter()

@router.get("")
async def list_vendors():
    return {"vendors": [], "message": "Vendor management endpoint — extend as needed"}
