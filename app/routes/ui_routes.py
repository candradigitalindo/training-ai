from fastapi import APIRouter, Request

from app.controllers.ui_controller import dashboard

router = APIRouter()


@router.get("/")
def dashboard_page(request: Request):
    return dashboard(request)
