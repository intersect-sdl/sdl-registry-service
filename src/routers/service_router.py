from typing import Annotated, Any

from fastapi import APIRouter, Header, Request, Response, HTTPException
from loguru import logger
from rdflib import Graph, URIRef

from rdflib.namespace import DCAT
from intersect_sdl.ldp import LDPResponse
from intersect_sdl.models.ldp import DirectContainer

import json


class JSONLDResponse(Response):
    media_type = "application/json-ld"

    def render(self, content: Any) -> bytes:
        return content.serialize(format="json-ld")


class RDFTurtleResponse(Response):
    media_type = "text/turtle"


registry_service_router = APIRouter(
    default_response_class=LDPResponse, tags=["service"]
)

RDF_EXAMPLE_STRING = """\
@prefix dcat: <http://www.w3.org/ns/dcat#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix ldp: <http://www.w3.org/ns/ldp#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .

<http://data.example.com/repository/> a owl:NamedIndividual,
        dcat:Catalog,
        ldp:DirectContainer ;
    dcterms:description "Catalog of all the Data managed by the ACL data management system."@en ;
    dcterms:publisher <http://data.example.gov/org/> ;
    dcterms:title "Example.com Data Catalog"@en ;
    dcat:catalog <http://data.example.com/repository/example_repository/> .
"""


@registry_service_router.get(
    "/",
    responses={
        404: {"description": "The item was not found"},
        200: {
            "description": "Item requested by ID",
            "content": {
                "application/json-ld": {
                    "example": json.loads(
                        Graph()
                        .parse(data=RDF_EXAMPLE_STRING)
                        .serialize(format="json-ld")
                    )
                },
                "text/turtle": {"example": RDF_EXAMPLE_STRING},
            },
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
) -> LDPResponse:
    """
    list the repositories managed by the service
    """
    repository_base = "http://acl.intersect.ornl.gov/"
    subject: URIRef = URIRef(value="dms/drs/", base=repository_base)
    g: Graph = DirectContainer().to_graph(subject=subject)

    # get the root for the graph
    logger.info("Request: ", request)
    if request.app.state.store:
        res = request.app.state.store.predicate_objects(subject=subject)
        for p, o in res:
            g.add((subject, p, o))

            logger.info("p: {}", p)
            if (
                p == DCAT["catalog"]
                or p == DCAT["dataset"]
                or p == DCAT["distribution"]
            ):
                child = o
                logger.info("Child Subject: {}", o)
                for p, o in request.app.state.store.predicate_objects(subject=child):
                    if not (
                        p == DCAT["catalog"]
                        or p == DCAT["dataset"]
                        or p == DCAT["distribution"]
                    ):
                        g.add((child, p, o))
    else:
        logger.error("Store is not initialized")

    return LDPResponse(g, request)


@registry_service_router.options("/")
def get_repository_options(repository_name):
    raise HTTPException(status_code=401)
    return {"repository_name": repository_name}


@registry_service_router.head("/")
def get_repository_headers(repository_name):
    raise HTTPException(status_code=401)
    return {"repository_name": repository_name}


@registry_service_router.post("/")
def create_repository(repository_name):
    """
    Create a new Repository
    """
    raise HTTPException(status_code=401)
