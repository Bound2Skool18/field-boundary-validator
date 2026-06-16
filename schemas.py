from geojson_pydantic import Feature
from pydantic import BaseModel

class ValidationResponse(BaseModel):
    valid: bool 
    errors: list[str]
    area_acres: float | None = None
    centroid: dict | None = None 
    