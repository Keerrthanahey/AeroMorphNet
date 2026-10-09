"""Airfoil geometry and SMA unit tests."""

import numpy as np
import pytest

from app.services.airfoil import compute_airfoil_properties, naca_4digit, validate_airfoil
from app.services.parsec import parsec_geometry, parsec_properties, parsec_valid
from app.services.sma import SMAConfig, actuation_energy_estimate, validate_sma

REFERENCE = {"Z_up": 0.07912, "Z_xxup": -0.6448, "Z_lo": -0.03379, "Z_xxlo": 0.6748}


def test_naca0012_is_symmetric():
    geom = naca_4digit("0012", n_points=80)
    xu = np.array(geom["upper"])
    xl = np.array(geom["lower"])
    assert np.allclose(xu[:, 1], -xl[:, 1], atol=1e-6)
    assert np.allclose(xu[:, 0], xl[:, 0], atol=1e-6)


def test_naca2411_has_positive_camber():
    geom = naca_4digit("2411", n_points=120)
    props = compute_airfoil_properties(geom["upper"], geom["lower"])
    assert 0.10 <= props["max_thickness"] <= 0.15
    assert props["max_camber"] > 0.01


def test_naca_rejects_bad_code():
    with pytest.raises(ValueError):
        naca_4digit("24")


def test_parsec_reference_geometry_is_valid_and_closed():
    geom = parsec_geometry(**REFERENCE, n_points=160)
    valid, errors = parsec_valid(geom["upper"], geom["lower"])
    assert valid, errors
    xu = np.array(geom["upper"])
    xl = np.array(geom["lower"])
    # leading and trailing edges meet
    assert abs(xu[0, 1] - xl[0, 1]) < 1e-6
    assert abs(xu[-1, 1] - xl[-1, 1]) < 1e-3
    # upper above lower everywhere
    assert np.all(xu[:, 1] - xl[:, 1] > -1e-4)


def test_parsec_crest_height_is_respected():
    geom = parsec_geometry(**REFERENCE)
    z_up_max = max(z for _, z in geom["upper"])
    z_lo_min = min(z for _, z in geom["lower"])
    assert z_up_max == pytest.approx(REFERENCE["Z_up"], abs=2e-3)
    assert z_lo_min == pytest.approx(REFERENCE["Z_lo"], abs=2e-3)


def test_parsec_rejects_out_of_bounds():
    with pytest.raises(ValueError):
        parsec_geometry(0.5, -0.6, -0.03, 0.6)  # Z_up too large


def test_parsec_properties_positive_thickness():
    geom = parsec_geometry(**REFERENCE)
    props = parsec_properties(geom["upper"], geom["lower"])
    assert props["max_thickness"] > 0.05
    assert props["close_trailing_edge"] is True


def test_validate_airfoil_detects_inverted_surface():
    good = naca_4digit("0012", 60)
    bad = {"upper": good["lower"], "lower": good["upper"]}
    report = validate_airfoil(bad["upper"], bad["lower"])
    assert report["valid"] is False


def test_sma_validation_and_energy_estimate():
    cfg = SMAConfig(activation_temperature_C=55.0, applied_strain=0.02, number_of_actuators=2)
    ok, errors = validate_sma(cfg)
    assert ok, errors
    est = actuation_energy_estimate(cfg, displacement_m=0.01)
    assert est["energy_J"] > 0
    assert est["source"] == "ESTIMATE"


def test_sma_rejects_excess_strain():
    ok, errors = validate_sma(SMAConfig(applied_strain=0.2))
    assert not ok
    assert any("applied_strain" in e for e in errors)
