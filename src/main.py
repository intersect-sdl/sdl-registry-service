"""
Main module for the Registry Service.
Handles FastAPI application setup with proper configuration management.
Harmonized with other INTERSECT SDL services.
"""

import os
import signal
from contextlib import asynccontextmanager

from fastapi import FastAPI
from intersect_sdk import IntersectService
from loguru import logger
from rdflib.plugins.stores.sparqlstore import SPARQLStore

from .config.loader import load_config
from .intersect.capabilities import RegistryServiceCapabilityImplementation
from .routers.entity_router import router as entity_router
from .routers.service_router import registry_service_router

# Load configuration
config = load_config()

# API Tags for OpenAPI documentation
API_TAGS = [
    {
        "name": "service",
        "description": "Operations for the registry service",
    },
    {
        "name": "sample",
        "description": "Register samples with the Data Management System",
    },
    {
        "name": "observation",
        "description": "Register observations with the Data Management System",
    },
    {"name": "data assets", "description": "Manage metadata of data assets"},
]

# Global service instance
intersect_service: IntersectService | None = None


async def startup(app: FastAPI) -> None:
    """Startup logic for the registry service."""
    global intersect_service

    logger.info("INTERSECT SDL Registry Service starting up")

    # Initialize SPARQL store
    # TODO: Make SPARQL endpoint configurable
    app.state.store = SPARQLStore(
        query_endpoint="http://blazegraph:9999/blazegraph/namespace/registry/sparql"
    )
    app.state.config = config

    # Initialize INTERSECT service
    intersect_config = config.to_intersect_config()
    capability = RegistryServiceCapabilityImplementation()
    intersect_service = IntersectService([capability], intersect_config)

    logger.info("Starting Registry Service, use Ctrl+C to exit.")
    intersect_service.startup()

    app.state.intersect_service = intersect_service


async def shutdown(app: FastAPI) -> None:
    """Shutdown logic for the registry service."""
    logger.info("INTERSECT SDL Registry Service shutting down")

    if intersect_service is not None:
        intersect_service.shutdown()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Define startup and shutdown application logic."""
    try:
        await startup(app)
        yield
        await shutdown(app)
    except BaseException as e:
        logger.critical(f"Service error during lifecycle: {e}")
        # Stop the program since it's no point to continue
        os.kill(os.getpid(), signal.SIGTERM)
    finally:
        await shutdown(app)


class RegistryService(FastAPI):
    """Custom FastAPI application for the Registry Service."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


DESCRIPTION = """\
The Registry Service manages service registration and discovery.
Provides capabilities for service registration, heartbeat monitoring, and discovery.
"""

app = RegistryService(
    lifespan=lifespan,
    openapi_tags=API_TAGS,
    title="INTERSECT SDL Registry Service",
    description=DESCRIPTION,
    debug=config.debug,
)

# Include routers
app.include_router(registry_service_router)
app.include_router(entity_router)
