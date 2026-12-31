from collections.abc import Mapping
from urllib.parse import quote

import requests


class OpenEMRApiClient:
    """Read-only client for the OpenEMR FHIR API."""

    def __init__(
        self,
        app_url: str,
        bearer_token: str | None = None,
        timeout: float = 20,
    ):
        self.fhir_base_url = (
            f"{app_url.rstrip('/')}/apis/default/fhir"
        )
        self.bearer_token = bearer_token
        self.timeout = timeout
        self.session = requests.Session()

    def _headers(self, accept: str) -> dict[str, str]:
        headers = {"Accept": accept}
        if self.bearer_token:
            headers["Authorization"] = f"Bearer {self.bearer_token}"
        return headers

    def get_fhir_metadata(
        self, accept: str = "application/fhir+json"
    ) -> requests.Response:
        return self.session.get(
            f"{self.fhir_base_url}/metadata",
            headers=self._headers(accept),
            timeout=self.timeout,
        )

    def head_fhir_metadata(self) -> requests.Response:
        return self.session.head(
            f"{self.fhir_base_url}/metadata",
            headers=self._headers("application/fhir+json"),
            timeout=self.timeout,
        )

    def get_fhir_resource(
        self,
        resource_type: str,
        resource_id: str | None = None,
        params: Mapping[str, str | int] | None = None,
    ) -> requests.Response:
        path = quote(resource_type, safe="")
        if resource_id is not None:
            path = f"{path}/{quote(resource_id, safe='')}"

        return self.session.get(
            f"{self.fhir_base_url}/{path}",
            headers=self._headers("application/fhir+json"),
            params=params,
            timeout=self.timeout,
        )

    def close(self) -> None:
        self.session.close()
