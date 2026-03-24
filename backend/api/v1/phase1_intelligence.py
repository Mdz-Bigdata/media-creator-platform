from fastapi import APIRouter

from core.api_contract import success_response

router = APIRouter()


@router.get("")
async def intelligence_root():
    return success_response({"status": "ready"})
