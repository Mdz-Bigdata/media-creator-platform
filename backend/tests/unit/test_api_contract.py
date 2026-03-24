from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from starlette.responses import Response

from core.api_contract import error_response, success_response
from schemas.common import ErrorEnvelope, ListEnvelope
from schemas.job import AsyncJobResponse
from core.correlation import (
    CORRELATION_ID_HEADER,
    apply_correlation_id,
    bind_correlation_id,
    get_correlation_id,
    resolve_correlation_id,
)


def test_success_response_uses_standard_envelope():
    payload = {"status": "ok"}

    response = success_response(payload)

    assert response == {
        "success": True,
        "data": payload,
        "error": None,
        "meta": {},
    }


def test_error_response_uses_standard_envelope_with_correlation_id():
    error = {"code": "BAD_REQUEST", "message": "invalid input"}

    response = error_response(error, correlation_id="corr-123")

    assert response == {
        "success": False,
        "data": None,
        "error": error,
        "meta": {"correlation_id": "corr-123"},
    }


def test_correlation_helpers_propagate_existing_header():
    app = FastAPI()

    @app.get("/correlation")
    async def correlation_endpoint(request: Request):
        correlation_id = resolve_correlation_id(request)
        bind_correlation_id(request, correlation_id)
        response = Response(status_code=204)
        apply_correlation_id(response, correlation_id)

        assert get_correlation_id() == correlation_id
        assert request.state.correlation_id == correlation_id
        assert request.state.request_id == correlation_id
        return response

    client = TestClient(app)
    response = client.get(
        "/correlation", headers={CORRELATION_ID_HEADER: "incoming-corr-id"}
    )

    assert response.status_code == 204
    assert response.headers[CORRELATION_ID_HEADER] == "incoming-corr-id"


def test_correlation_helpers_generate_and_attach_header_when_missing():
    app = FastAPI()

    @app.get("/correlation")
    async def correlation_endpoint(request: Request):
        correlation_id = resolve_correlation_id(request)
        bind_correlation_id(request, correlation_id)
        response = Response(status_code=204)
        return apply_correlation_id(response, correlation_id)

    client = TestClient(app)
    response = client.get("/correlation")

    assert response.status_code == 204
    assert CORRELATION_ID_HEADER in response.headers
    assert response.headers[CORRELATION_ID_HEADER]
