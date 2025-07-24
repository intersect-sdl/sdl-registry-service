from typing import List
import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from rdflib.plugins.stores.sparqlstore import SPARQLStore

import os
import signal


from intersect_sdk import (
    HierarchyConfig,
    ControlPlaneConfig,
    IntersectService,
    IntersectServiceConfig,
)

from loguru import logger

from .config.loader import load_config

from .intersect.capabilities import RegistryServiceCapabilityImplementation
from .routers.service_router import registry_service_router

from .routers.entity_router import router as entity_router

API_TAGS = [
    {
        "name": "service",
        "description": "Operations for the registry service",
    },
    {
        "name": "sample",
        "description": "Register samples with the Data Management System",
        # "externalDocs": {
        #     "description": "Items external docs",
        #     "url": "https://fastapi.tiangolo.com/",
        # },
    },
    {
        "name": "observation",
        "description": "Register observations with the Data Management System",
        # "externalDocs": {
        #     "description": "Items external docs",
        #     "url": "https://fastapi.tiangolo.com/",
        # },
    },
    {"name": "data assets", "description": "Manage metadata of data assets"},
]

intersect_service_thread = None
intersect_service: IntersectService | None = None


# ---------------------------------------------------------
#
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Define startup and shutdown application logic.

    Handle unavailable RabbitMQ server during startup.

    :param service: FastAPI service.
    """
    try:
        await startup(app)
        yield
        await shutdown(app)

    except BaseException as why:
        logger.critical(f"MongoDB/RabbitMQ server is unreachable: {why.args[1]}.")

        # Stop the program since it's no point to continue.
        os.kill(os.getpid(), signal.SIGTERM)

    finally:
        await shutdown(app)


# ---------------------------------------------------------
# Startup code goes here
async def startup(app: FastAPI):
    logger.info("ACL Data Management System: Registry Service starting up")
    # intersect_service_thread = threading.Thread(
    #     target=default_intersect_lifecycle_loop, args=[intersect_service]
    # )
    # intersect_service_thread.start()
    if intersect_service is not None:
        intersect_service.startup()

    # @todo: use config
    app.state.store = SPARQLStore(
        query_endpoint="http://localhost:9999/blazegraph/namespace/repositories/sparql"
    )


# ---------------------------------------------------------
# Shutdown code goes here
async def shutdown(app: FastAPI):
    logger.info("ACL Data Management System: Registry Service shutting down")

    if intersect_service is not None:
        intersect_service.shutdown()


class RepositoryService(FastAPI):
    def __init__(self, *args: int, **kwargs: str):
        super().__init__(*args, **kwargs)


config = load_config()
controlPlaneConfigs: List[ControlPlaneConfig] = [
    ControlPlaneConfig(
        username="intersect_username",
        password="intersect_password",
        port=5672,
        protocol="amqp0.9.1",
    )
]

_config = IntersectServiceConfig(
    hierarchy=HierarchyConfig(
        organization=config.hierarchy.organization,
        facility=config.hierarchy.facility,
        system="dms",
        subsystem="data",
        service="registry",
    ),
    brokers=controlPlaneConfigs,
    data_stores={},
    status_interval=30.0,
)
capability = RegistryServiceCapabilityImplementation()
intersect_service = IntersectService([capability], _config)

app = RepositoryService(lifespan=lifespan, openapi_tags=API_TAGS)
app.include_router(registry_service_router)
app.include_router(entity_router)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
