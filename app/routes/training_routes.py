import asyncio
import json
from fastapi import APIRouter, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import StreamingResponse

from app.controllers.training_controller import (
    training_dependency_checks,
    training_dependencies,
    training_info,
    training_set_adapter,
    training_status,
)

router = APIRouter()


@router.get("/training")
def training_info_page(request: Request):
    return training_info(request)


@router.get("/api/training/status")
def training_status_api():
    return training_status()


@router.get("/api/training/dependencies")
def training_dependencies_api():
    return training_dependencies()


@router.get("/api/training/dependencies/check")
def training_dependencies_check_api():
    return training_dependency_checks()


@router.post("/api/training/adapter")
async def training_set_adapter_api(request: Request):
    return await training_set_adapter(request)


@router.get("/api/training/stream")
async def training_stream():
    async def event_generator():
        last_payload = None
        try:
            while True:
                payload = jsonable_encoder({"status": training_status()})
                payload_text = json.dumps(payload, sort_keys=True)
                if payload_text != last_payload:
                    last_payload = payload_text
                    yield f"data: {payload_text}\n\n"
                await asyncio.sleep(5)
                yield ": keep-alive\n\n"
        except asyncio.CancelledError:
            return

    headers = {
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "X-Accel-Buffering": "no",
    }
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers=headers,
    )
