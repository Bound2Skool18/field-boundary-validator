from fastapi import FastAPI, Request
from geojson_pydantic import Feature
from shapely.geometry import shape

from schemas import ValidationResponse
from validator import check_crs, check_self_intersection, check_minimum_acreage

app = FastAPI(
    title="Field Boundary Validator",
    description="Validates GeoJSON field boundaries for John Deere Operations Center",
    version="1.0.0"
)

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/validate", response_model=ValidationResponse)
async def validate_boundary(request: Request):
    errors = []
    area_acres = None
    centroid = None

    raw = await request.json()

    try:
        check_crs(raw)
    except ValueError as e:
        errors.append(str(e))

    try:
        feature = Feature(**raw)
    except Exception as e:
        errors.append(f"Invalid GeoJSON: {str(e)}")
        return ValidationResponse(valid=False, errors=errors)

    geom = shape(feature.geometry.model_dump())

    try:
        check_self_intersection(geom)
    except ValueError as e:
        errors.append(str(e))

    try:
        area_acres = check_minimum_acreage(geom)
    except ValueError as e:
        errors.append(str(e))

    if errors:
        return ValidationResponse(valid=False, errors=errors)

    centroid_point = geom.centroid
    centroid = {"lon": round(centroid_point.x, 6), "lat": round(centroid_point.y, 6)}

    return ValidationResponse(
        valid=True,
        errors=[],
        area_acres=area_acres,
        centroid=centroid
    )