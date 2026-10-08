def test_health_returns_ok(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["service"] == "AeroMorphNet API"
    assert body["status"] in {"ok", "degraded"}
    assert isinstance(body["integrations"], dict)


def test_health_reports_unconnected_integrations_explicitly(client):
    body = client.get("/api/health").json()
    for key in ("ansys_bridge", "pyansys", "xfoil", "su2", "mlflow"):
        assert body["integrations"][key] in {"CONNECTED", "NOT CONNECTED"}


def test_meta_endpoint(client):
    body = client.get("/api/meta").json()
    assert body["name"] == "AeroMorphNet"
    assert len(body["validation_levels"]) == 7
    assert "EXPERIMENTAL" in body["data_sources"]
