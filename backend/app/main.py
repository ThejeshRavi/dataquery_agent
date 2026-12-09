
from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.app.services.database_service import (
    initialize_database
)

from backend.app.services.persistence_service import (
    initialize_audit_database
)

from backend.app.api.upload import router as upload_router
from backend.app.api.datasets import router as datasets_router
from backend.app.api.validation import router as validation_router
from backend.app.api.operations import router as operations_router
from backend.app.api.lookup import router as lookup_router
from backend.app.api.chat import router as chat_router
from backend.app.api.history import router as history_router
from backend.app.api.export import router as export_router


@asynccontextmanager
async def lifespan(app: FastAPI):

    initialize_database()
    initialize_audit_database()

    print("DuckDB database initialized successfully.")
    print("Operation audit database initialized.")

    yield


app = FastAPI(
    title="DataQuery AI",
    description=(
        "AI-powered data validation, retrieval, "
        "lookup, reconciliation and audit platform"
    ),
    version="0.6.0",
    lifespan=lifespan
)


app.include_router(upload_router)
app.include_router(datasets_router)
app.include_router(validation_router)
app.include_router(operations_router)
app.include_router(lookup_router)
app.include_router(chat_router)
app.include_router(history_router)
app.include_router(export_router)


@app.get("/")
def root():

    return {
        "application": "DataQuery AI",
        "status": "running",
        "version": "0.6.0"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }
