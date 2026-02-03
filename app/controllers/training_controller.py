from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.services.training_service import TrainingService


templates = Jinja2Templates(directory="app/views")
service = TrainingService()


def training_info(request: Request) -> HTMLResponse:
    config = service.get_config()
    status = service.get_status()
    dependencies = service.get_dependencies()
    dependency_checks = service.get_dependency_checks()
    tracking = service.get_tracking()
    data_source = service.get_data_source()
    adapter_policy = service.get_adapter_policy()
    return templates.TemplateResponse(
        "training_info.html",
        {
            "request": request,
            "config": config,
            "status": status,
            "dependencies": dependencies,
            "dependency_checks": dependency_checks,
            "tracking": tracking,
            "data_source": data_source,
            "adapter_policy": adapter_policy,
        },
    )


def training_status() -> dict:
    return service.get_status().model_dump()


def training_dependencies() -> dict:
    return {"dependencies": service.get_dependencies()}


def training_dependency_checks() -> dict:
    return {"dependencies": service.get_dependency_checks()}


async def training_set_adapter(request: Request) -> dict:
    payload = await request.json()
    name = str(payload.get("name", "")).strip()
    return service.set_active_adapter(name)
