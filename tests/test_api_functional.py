"""Pruebas funcionales de la API (recorridos completos del caso)."""


def test_full_flow_create_get_update_list(client, incident_payload):
    created = client.post("/incidents", json=incident_payload)
    assert created.status_code == 201
    body = created.json()
    assert body["priority"] == "critical" and body["status"] == "open"

    incident_id = body["id"]
    assert client.get(f"/incidents/{incident_id}").json()["institution"] == "Centro de Salud Norte"

    updated = client.patch(f"/incidents/{incident_id}/status", json={"status": "in_progress"})
    assert updated.status_code == 200 and updated.json()["status"] == "in_progress"

    listed = client.get("/incidents")
    assert listed.status_code == 200 and len(listed.json()) == 1


def test_duplicate_incident_returns_409(client, incident_payload):
    assert client.post("/incidents", json=incident_payload).status_code == 201
    variant = {**incident_payload, "institution": "  centro de salud norte "}
    dup = client.post("/incidents", json=variant)
    assert dup.status_code == 409
    assert dup.json()["error"] == "duplicate"


def test_invalid_input_returns_422(client, incident_payload):
    bad = {**incident_payload, "affected_people": -3, "impact": "urgent"}
    assert client.post("/incidents", json=bad).status_code == 422


def test_validation_errors_are_in_spanish(client, incident_payload):
    bad = {**incident_payload, "affected_people": -100, "institution": "x", "impact": "urgent", "foo": 1}
    response = client.post("/incidents", json=bad)
    assert response.status_code == 422
    body = response.json()
    assert body["error"] == "validation_error"
    messages = {item["loc"][-1]: item["msg"] for item in body["detail"]}
    assert messages["affected_people"] == "Debe ser mayor o igual a 0"
    assert messages["institution"] == "Debe tener al menos 2 caracteres"
    assert messages["impact"].startswith("Valor no válido; los permitidos son:")
    assert messages["foo"] == "Campo no permitido"


def test_missing_fields_and_unknown_route_are_in_spanish(client):
    missing = client.post("/incidents", json={})
    assert missing.status_code == 422
    assert all(item["msg"] == "El campo es obligatorio" for item in missing.json()["detail"])

    unknown = client.get("/ruta-inexistente")
    assert unknown.status_code == 404
    assert unknown.json() == {"error": "http_error", "detail": "Recurso no encontrado"}


def test_unknown_incident_returns_404(client):
    response = client.get("/incidents/9999")
    assert response.status_code == 404
    assert response.json()["error"] == "not_found"
