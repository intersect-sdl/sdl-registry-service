from fastapi import APIRouter, Header, Request
from typing import Annotated

from rdflib import Graph, URIRef
from rdflib.namespace import SOSA
from loguru import logger

from intersect_sdl.ldp import LDPResponse
from intersect_sdl.models.ldp import DirectContainer

registry_sample_router = APIRouter(tags=["service"])


@registry_sample_router.get(
    "/",
    responses={
        404: {"description": "The item was not found"},
        200: {
            "description": "Item requested by ID",
        },
    },
)
def list_repositories(
    request: Request,
    accept: Annotated[
        str | None,
        Header(
            title="Accept Header",
            description="""The Accept header can be used to change the returned content type.""",
        ),
    ] = None,
    prefer: Annotated[
        str | None,
        Header(
            title="Prefer Header",
            description="The prefer header can be used to control how the server responds to a request. For more details, see https://www.w3.org/TR/ldp/#prefer-parameters",
        ),
    ] = None,
):
    """
    list the samples managed by the service
    """


@registry_sample_router.get(
    "/{sample}",
    responses={
        404: {"description": "The item was not found"},
        200: {
            "description": "Item requested by ID",
        },
    },
)
def get_sample(
    sample: str,
    request: Request,
    accept: Annotated[
        str | None,
        Header(
            title="Accept Header",
            description="""The Accept header can be used to change the returned content type.""",
        ),
    ] = None,
) -> LDPResponse:
    """
    Get the Sample
    """
    repository_base = "http://acl.intersect.ornl.gov/"
    subject: URIRef = URIRef(
        value="dms/registry/{sample}".format(sample=sample), base=repository_base
    )
    g: Graph = DirectContainer().to_graph(subject=subject)
    if request.app.state.store:
        res = request.app.state.store.predicate_objects(subject=subject)
        for p, o in res:
            g.add((subject, p, o))
    else:
        logger.error("Store is not initialized")

    return LDPResponse(g, request)
