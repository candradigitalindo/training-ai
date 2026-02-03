from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

from app.routes.training_routes import router as training_router
from app.routes.ui_routes import router as ui_router

load_dotenv()

app = FastAPI(title="QLoRA Training UI")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(ui_router)
app.include_router(training_router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
