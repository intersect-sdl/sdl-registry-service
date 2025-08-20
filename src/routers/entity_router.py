import uuid

from fastapi import APIRouter, Request
from intersect_sdl.ldp import LDPResponse
from pydantic import BaseModel
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import DCTERMS, RDF, RDFS

router = APIRouter(tags=["entity"])


# --- Input Model ---
class EntityRegistration(BaseModel):
    type: str  # RDF class URI (e.g., "sosa:Sensor")
    label: str | None = None
    description: str | None = None
    store: str  # Logical storage destination (e.g., named graph or container)


# --- Core Registration Logic ---
def register_generic_entity(
    type_uri: str, label: str | None, description: str | None, store: str
):
    """
    Registers a generic RDF entity with a unique URI and optional metadata.

    Args:
        type_uri (str): RDF class of the entity (e.g., "http://www.w3.org/ns/sosa/Sensor").
        label (str, optional): Human-readable label for the entity.
        description (str, optional): Description or comment.
        store (str): Logical store/container URI fragment.

    Returns:
        tuple: (URI string, RDF graph with entity triples)
    """
    base_uri = "https://example.org/entities/"
    entity_id = str(uuid.uuid4())
    entity_uri = URIRef(f"{base_uri}{entity_id}")
    g = Graph()

    g.add((entity_uri, RDF.type, URIRef(type_uri)))
    if label:
        g.add((entity_uri, RDFS.label, Literal(label)))
    if description:
        g.add((entity_uri, DCTERMS.description, Literal(description)))
    g.add((entity_uri, DCTERMS.isPartOf, URIRef(f"https://example.org/store/{store}")))

    return str(entity_uri), g


@router.post("/entity")
async def register_entity(request: Request, payload: EntityRegistration) -> LDPResponse:
    """
    Create a new entity
    """
    graph = (
        register_generic_entity(
            type_uri=payload.type,
            label=payload.label,
            description=payload.description,
            store=payload.store,
        ),
    )
    return LDPResponse(graph=graph, request=request)
