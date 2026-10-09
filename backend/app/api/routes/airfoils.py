"""Airfoil endpoints."""

from fastapi import APIRouter, HTTPException

from app.services.airfoil import naca_4digit, parsec_geometry, validate_airfoil, compute_airfoil_properties

router = APIRouter(prefix="/api/v1/airfoils", tags=["airfoils"])


@router.post("/generate")
def generate_airfoil(params: dict):
    """Generate an airfoil geometry."""
    method = params.get("method", "naca")

    try:
        if method == "naca":
            code = params.get("code", "0012")
            result = naca_4digit(code, n_points=100)
            properties = compute_airfoil_properties(result["upper"], result["lower"])
            return {
                "method": "naca",
                "code": code,
                "upper_surface": result["upper"][:10],  # Sample for API
                "lower_surface": result["lower"][:10],
                "properties": properties,
                "n_total_points": 100,
            }
        elif method == "parsec":
            result = parsec_geometry(
                rle=params.get("rle", 0.01),
                x_up=params.get("x_up", 0.4),
                z_up=params.get("z_up", 0.05),
                x_lo=params.get("x_lo", 0.4),
                z_lo=params.get("z_lo", -0.02),
            )
            properties = compute_airfoil_properties(result["upper"], result["lower"])
            return {
                "method": "parsec",
                "upper_surface": result["upper"][:10],
                "lower_surface": result["lower"][:10],
                "properties": properties,
                "n_total_points": 100,
            }
        else:
            raise ValueError(f"Unknown method: {method}")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/validate")
def validate_geometry(params: dict):
    """Validate airfoil geometry."""
    try:
        upper = params.get("upper", [])
        lower = params.get("lower", [])
        result = validate_airfoil(upper, lower)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("")
def list_airfoils():
    """List saved airfoils."""
    return {"items": [], "total": 0}


@router.post("")
def save_airfoil(airfoil: dict):
    """Save an airfoil configuration."""
    return {"id": "airfoil_1", "name": airfoil.get("name"), "saved": True}
