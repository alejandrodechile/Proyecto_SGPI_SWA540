"""Integración con el sistema heredado mediante dependencias simuladas."""
from unittest.mock import Mock

from app.api.dependencies import get_legacy_adapter
from app.domain.entities import Impact, Incident, Priority
from app.infrastructure.legacy_adapter import to_legacy_record
from app.main import app


def test_adapter_translates_to_legacy_contract():
    inc = Incident("Hospital Sur", "clinical_system", "Servicio no disponible",
                   Impact.HIGH, 150, Priority.CRITICAL, id=7)
    record = to_legacy_record(inc)
    assert record["ORGANIZACION"] == "HOSPITAL SUR"
    assert record["SEVERIDAD"] == 1
    assert record["NRO_TICKET"] == "SGPI-000007"


def test_api_publishes_to_legacy_using_mock(client, incident_payload):
    legacy_mock = Mock()
    legacy_mock.publish_incident.return_value = {"accepted": True}
    app.dependency_overrides[get_legacy_adapter] = lambda: legacy_mock
    response = client.post("/incidents", json=incident_payload)
    assert response.status_code == 201
    legacy_mock.publish_incident.assert_called_once()
    sent = legacy_mock.publish_incident.call_args.args[0]
    assert sent.priority == Priority.CRITICAL


def test_legacy_failure_does_not_lose_incident(client, incident_payload):
    legacy_mock = Mock()
    legacy_mock.publish_incident.side_effect = ConnectionError("heredado caído")
    app.dependency_overrides[get_legacy_adapter] = lambda: legacy_mock
    response = client.post("/incidents", json=incident_payload)
    assert response.status_code == 201
    assert client.get(f"/incidents/{response.json()['id']}").status_code == 200
