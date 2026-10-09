"""End-to-end API workflow: dataset -> train -> predict -> optimize -> simulate -> experiment."""

FEATURES = {
    "AoA_deg": 5.0,
    "Re": 1_000_000.0,
    "Mach": 0.1,
    "Z_up": 0.079,
    "Z_xxup": -0.64,
    "Z_lo": -0.034,
    "Z_xxlo": 0.67,
    "SMA_activation": 0.0,
    "SMA_displacement": 0.0,
    "morphing_angle_deg": 0.0,
}


def test_health_and_system_info(client):
    health = client.get("/api/v1/health")
    assert health.status_code == 200
    assert health.json()["service"]
    assert client.get("/api/v1/health/ready").status_code == 200
    info = client.get("/api/v1/system/info").json()
    assert "features" in info and "targets" in info


def test_airfoil_generate_save_get_delete(client):
    gen = client.post("/api/v1/airfoils/generate", json={"family": "PARSEC"})
    assert gen.status_code == 200
    assert gen.json()["validation"]["valid"] is True

    save = client.post("/api/v1/airfoils", json={"name": "unit-test-airfoil"})
    assert save.status_code == 201
    aid = save.json()["id"]
    assert client.get(f"/api/v1/airfoils/{aid}").status_code == 200
    assert client.delete(f"/api/v1/airfoils/{aid}").status_code == 204
    assert client.get(f"/api/v1/airfoils/{aid}").status_code == 404


def test_invalid_airfoil_is_rejected(client):
    bad = client.post("/api/v1/airfoils/generate", json={"family": "PARSEC", "Z_up": 0.5})
    assert bad.status_code == 422


def test_sma_create_and_stateless_estimate(client):
    created = client.post(
        "/api/v1/sma/configurations",
        json={"number_of_actuators": 2, "SMA_displacement": 0.01},
    )
    assert created.status_code == 201
    body = created.json()
    assert "actuation_estimate" in body
    assert body["actuation_estimate"]["source"] == "ESTIMATE"

    est = client.post("/api/v1/sma/estimate", json={"number_of_actuators": 1})
    assert est.status_code == 200
    assert est.json()["actuation_estimate"]["energy_J"] >= 0


def test_full_workflow(client):
    # 1. synthetic dataset
    dataset = client.post("/api/v1/datasets", json={"name": "workflow", "n_samples": 120, "seed": 11})
    assert dataset.status_code == 201
    ds_id = dataset.json()["id"]

    # 2. train (fast sklearn baseline) through the spec training-job route
    train = client.post(
        "/api/v1/training/jobs",
        json={"dataset_id": ds_id, "family": "random_forest", "version": "v1", "seed": 11},
    )
    assert train.status_code == 201, train.text
    assert train.json()["status"] == "completed"
    job_id = train.json()["job_id"]
    assert client.get(f"/api/v1/training/jobs/{job_id}").status_code in (200, 404)

    # 3. model registry + held-out evaluation
    models = client.get("/api/v1/models").json()["items"]
    assert models
    mid = models[0]["id"]
    ev = client.post(f"/api/v1/models/{mid}/evaluate")
    assert ev.status_code == 200
    assert ev.json()["evaluated"] is True

    # 4. prediction with provenance
    pred = client.post("/api/v1/predictions", json={"features": FEATURES})
    assert pred.status_code == 201, pred.text
    pred_body = pred.json()
    assert pred_body["source"] == "SURROGATE"
    assert pred_body["predictions"]
    pid = pred_body["prediction_id"]
    assert client.get(f"/api/v1/predictions/{pid}").status_code == 200

    # 5. optimization job against the surrogate
    opt = client.post(
        "/api/v1/optimization/jobs",
        json={"n_particles": 8, "n_iterations": 5, "seed": 1},
    )
    assert opt.status_code == 201, opt.text
    oj = opt.json()["run_id"]
    opt_results = client.get(f"/api/v1/optimization/jobs/{oj}/results")
    assert opt_results.status_code == 200
    assert opt_results.json()["best_variables"]

    # 6. simulation job (synthetic adapter)
    sim = client.post(
        "/api/v1/simulations/jobs",
        json={"design_id": "wf_design_1", "design": {"design_id": "wf_design_1"}},
    )
    assert sim.status_code == 201, sim.text
    sj = sim.json()["job_id"]
    sim_results = client.get(f"/api/v1/simulations/jobs/{sj}/results")
    assert sim_results.status_code == 200

    adapters = client.get("/api/v1/simulations/adapters").json()["adapters"]
    assert any(a["name"] == "SYNTHETIC" for a in adapters)

    # 7. experiment record
    exp = client.post("/api/v1/experiments", json={"name": "workflow-experiment", "source": "SURROGATE"})
    assert exp.status_code == 201
    assert client.get("/api/v1/experiments").json()["total"] >= 1
