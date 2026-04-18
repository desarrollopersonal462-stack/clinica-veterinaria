"""Aplicación FastAPI principal."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.owners import router as owners_router
from app.api.patients import router as patients_router
from app.api.appointments import router as appointments_router
from app.api.treatments import router as treatments_router
from app.api.invoices import router as invoices_router
from app.graphql.schema import graphql_router
from app.scheduler import start_scheduler, stop_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(title="Clínica Veterinaria API", lifespan=lifespan)

# CORS — permite que el frontend llame a la API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# REST endpoints
app.include_router(owners_router)
app.include_router(patients_router)
app.include_router(appointments_router)
app.include_router(treatments_router)
app.include_router(invoices_router)

# GraphQL — playground interactivo en /graphql
app.include_router(graphql_router, prefix="/graphql")


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
