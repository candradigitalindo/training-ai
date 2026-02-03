from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.services.training_service import TrainingService


templates = Jinja2Templates(directory="app/views")
service = TrainingService()


def dashboard(request: Request) -> HTMLResponse:
    config = service.get_config()
    status = service.get_status()
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "config": config, "status": status},
    )
