import os

import pytest


NONEXISTENT_RESOURCE_ID = "00000000-0000-0000-0000-000000000000"
RESOURCE_TYPES = ("Patient", "Practitioner", "Encounter", "Observation")


def _authorized_resource_case(resource_type: str):
    resource_id_env = f"OPENEMR_FHIR_TEST_{resource_type.upper()}_ID"
    configured = bool(
        os.getenv("OPENEMR_API_TOKEN") and os.getenv(resource_id_env)
    )
    return pytest.param(
        resource_type,
        resource_id_env,
        id=resource_type,
        marks=pytest.mark.skipif(
            not configured,
            reason=(
                "requires OPENEMR_API_TOKEN and a configured synthetic "
                "resource ID"
            ),
        ),
    )


AUTHORIZED_RESOURCE_CASES = tuple(
    _authorized_resource_case(resource_type)
    for resource_type in RESOURCE_TYPES
)
AUTHORIZED_RESOURCE_TYPES = tuple(
    pytest.param(
        resource_type,
        id=resource_type,
        marks=pytest.mark.skipif(
            not os.getenv("OPENEMR_API_TOKEN"),
            reason="requires an authorized OPENEMR_API_TOKEN",
        ),
    )
    for resource_type in RESOURCE_TYPES
)


@pytest.mark.parametrize(
    "resource_type, resource_id_env",
    AUTHORIZED_RESOURCE_CASES,
)
def test_authorized_fhir_resource_search_returns_matching_bundle(
    fhir_api_client, resource_type, resource_id_env
):
    resource_id = os.environ[resource_id_env]
    response = fhir_api_client.get_fhir_resource(
        resource_type,
        params={"_id": resource_id},
    )

    assert response.status_code == 200
    bundle = response.json()
    assert isinstance(bundle, dict)
    assert bundle.get("resourceType") == "Bundle"
    assert bundle.get("type") == "searchset"
    entries = bundle.get("entry", [])
    assert isinstance(entries, list)
    assert len(entries) == 1
    entry = entries[0]
    assert isinstance(entry, dict)
    resource = entry.get("resource")
    assert isinstance(resource, dict)
    assert resource.get("resourceType") == resource_type
    id_matches = resource.get("id") == resource_id
    assert id_matches, f"{resource_type} search ID did not match configuration"


@pytest.mark.parametrize(
    "resource_type, resource_id_env",
    AUTHORIZED_RESOURCE_CASES,
)
def test_authorized_fhir_resource_read_returns_matching_resource(
    fhir_api_client, resource_type, resource_id_env
):
    resource_id = os.environ[resource_id_env]
    response = fhir_api_client.get_fhir_resource(
        resource_type,
        resource_id=resource_id,
    )

    assert response.status_code == 200
    resource = response.json()
    assert isinstance(resource, dict)
    assert resource.get("resourceType") == resource_type
    id_matches = resource.get("id") == resource_id
    assert id_matches, f"{resource_type} read ID did not match configuration"


@pytest.mark.parametrize("resource_type", AUTHORIZED_RESOURCE_TYPES)
def test_authorized_fhir_resource_search_with_unmatched_id_is_empty(
    fhir_api_client, resource_type
):
    response = fhir_api_client.get_fhir_resource(
        resource_type,
        params={"_id": NONEXISTENT_RESOURCE_ID},
    )

    assert response.status_code == 200
    bundle = response.json()
    assert isinstance(bundle, dict)
    assert bundle.get("resourceType") == "Bundle"
    assert bundle.get("type") == "searchset"
    entries = bundle.get("entry", [])
    assert isinstance(entries, list)
    assert not entries
    if "total" in bundle:
        assert bundle["total"] == 0


@pytest.mark.parametrize("resource_type", AUTHORIZED_RESOURCE_TYPES)
def test_authorized_fhir_resource_read_with_nonexistent_id_returns_not_found(
    fhir_api_client, resource_type
):
    response = fhir_api_client.get_fhir_resource(
        resource_type,
        resource_id=NONEXISTENT_RESOURCE_ID,
    )

    assert response.status_code == 404


@pytest.mark.skipif(
    not os.getenv("OPENEMR_API_TOKEN"),
    reason="requires an authorized OPENEMR_API_TOKEN",
)
def test_authorized_patient_search_honors_count_page_size(fhir_api_client):
    response = fhir_api_client.get_fhir_resource(
        "Patient",
        params={"_count": 1},
    )

    assert response.status_code == 200
    bundle = response.json()
    assert isinstance(bundle, dict)
    assert bundle.get("resourceType") == "Bundle"
    assert bundle.get("type") == "searchset"
    entries = bundle.get("entry", [])
    assert isinstance(entries, list)
    assert len(entries) <= 1
