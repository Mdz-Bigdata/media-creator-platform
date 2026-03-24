from fastapi import APIRouter, WebSocket

from core.api_contract import success_response

router = APIRouter()


@router.get("")
async def ws_root():
    return success_response({"status": "ready"})


@router.websocket("/")
async def websocket_root(websocket: WebSocket):
    await websocket.accept()
    await websocket.send_json(
        {
            "type": "job.updated",
            "project_id": "proj_1",
            "job_id": "job_1",
            "status": "running",
            "progress": 25,
            "message": "Downloading source",
        }
    )
    await websocket.close()
