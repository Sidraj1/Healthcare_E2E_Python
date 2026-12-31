
import pytest


API_RESPONSE_LIMIT_SECONDS = 10
NONEXISTENT_RESOURCE_ID = "00000000-0000-0000-0000-000000000000"


def test_fhir_metadata_endpoint_returns_success(fhir_api_client):
    """Verify status, JSON content type, and the API response-time target."""
    response = fhir_api_client.get_fhir_metadata()

    assert response.status_code == 200
    assert response.headers.get("Content-Type", "").lower().startswith(
        "application/json"
    )
    assert response.elapsed.total_seconds() < API_RESPONSE_LIMIT_SECONDS


def test_fhir_metadata_returns_valid_capability_statement(fhir_api_client):
    """Validate mandatory fields and documented read/search capabilities."""
    response = fhir_api_client.get_fhir_metadata()
    assert response.status_code == 200
    data = response.json()

    assert data.get("resourceType") == "CapabilityStatement"
    assert data.get("status") == "active"
    assert isinstance(data.get("date"), str)
    assert isinstance(data.get("kind"), str)
    assert data.get("fhirVersion") == "4.0.1"
    formats = data.get("format")
    assert isinstance(formats, list)
    assert all(isinstance(media_type, str) for media_type in formats)
    assert "application/json" in formats
    assert isinstance(data.get("rest"), list)
    assert len(data["rest"]) > 0

    server = next(
        item for item in data["rest"] if item.get("mode") == "server"
    )
    resources = {
        item.get("type"): item
        for item in server.get("resource", [])
    }
    expected_search_params = {
        "Patient": {"_id", "name", "birthdate"},
        "Practitioner": {"_id", "name", "active"},
        "Encounter": {"_id", "patient", "date"},
        "Observation": {"_id", "patient", "code", "category", "date"},
    }

    for resource_type, required_params in expected_search_params.items():
        resource = resources[resource_type]
        interactions = {
            interaction.get("code")
            for interaction in resource.get("interaction", [])
        }
        assert {"read", "search-type"} <= interactions
        search_params = resource.get("searchParam")
        assert isinstance(search_params, list)
        assert required_params <= {
            parameter.get("name") for parameter in search_params
        }


def test_fhir_metadata_falls_back_to_json_for_unsupported_accept(
    fhir_api_client,
):
    response = fhir_api_client.get_fhir_metadata(accept="application/xml")

    assert response.status_code == 200
    assert response.headers.get("Content-Type", "").lower().startswith(
        "application/json"
    )


def test_head_is_not_supported_for_fhir_metadata(
    unauthenticated_fhir_api_client,
):
    response = unauthenticated_fhir_api_client.head_fhir_metadata()

    assert response.status_code == 404


@pytest.mark.parametrize(
    "resource_type",
    ("Patient", "Practitioner", "Encounter", "Observation"),
)
def test_fhir_resource_search_requires_authorization(
    unauthenticated_fhir_api_client, resource_type
):
    response = unauthenticated_fhir_api_client.get_fhir_resource(
        resource_type,
        params={"_id": NONEXISTENT_RESOURCE_ID},
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    "resource_type",
    ("Patient", "Practitioner", "Encounter", "Observation"),
)
def test_fhir_resource_read_requires_authorization(
    unauthenticated_fhir_api_client, resource_type
):
    response = unauthenticated_fhir_api_client.get_fhir_resource(
        resource_type,
        resource_id=NONEXISTENT_RESOURCE_ID,
    )

    assert response.status_code == 401

