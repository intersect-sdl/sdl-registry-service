from fastapi import Request, APIRouter
from pydantic import BaseModel
from intersect_sdl.ldp import LDPResponse

router = APIRouter(tags=["entity"])


# --- Input Model ---
class EntityRegistration(BaseModel):
    type: str  # RDF class URI (e.g., "sosa:Sensor")
    label: str | None = None
    description: str | None = None
    store: str  # Logical storage destination (e.g., named graph or container)


@router.post("/entity")
async def register_entity(payload: EntityRegistration) -> LDPResponse:
    """
    Create a new entity
    """
    graph = (
        register_entity(
            type_uri=payload.type,
            label=payload.label,
            description=payload.description,
            store=payload.store,
        ),
    )
    request: Request
    return LDPResponse(graph=graph, request=request)
