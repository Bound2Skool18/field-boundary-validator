from shapely.geometry import shape 
from shapely.validation import explain_validity
from pyproj import Transformer

MINIMUM_ACRES = 1.0
SQUARE_METERS_PER_ACRE = 4047.0

def check_crs(feature: dict) -> None: 
    crs = feature.get("crs")
    if crs is None:
        return 
    properties = crs.get("properties", {})
    name = properties.get("name", "")
    if "4326" not in name and "CRS84" not in name: 
        raise ValueError(
            f"Invalid CRS: '{name}'. Field boundaties must use WGS84 (EPSG:4326)."
        )

def check_self_intersection(geom) -> None:
    if not geom.is_valid:
        reason = explain_validity(geom)
        raise ValueError(
            f"Field boundary is self-intersecting or invalid: {reason}"
        )

def check_minimum_acreage(geom) -> float:
    transformer = Transformer.from_crs("EPSG:4326", "EPSG:6933", always_xy=True)
    projected = shape({
        "type": geom.geom_type,
        "coordinates": _transform_coords(geom, transformer)
    })
    area_m2 = projected.area 
    area_acres = area_m2 / SQUARE_METERS_PER_ACRE
    if area_acres < MINIMUM_ACRES:
        raise ValueError(
            f"Field is too small: {area_acres:.2f} acres. Minimum is {MINIMUM_ACRES} acre."
        )
    return round(area_acres, 2)

def _transform_coords(geom, transformer):
    if geom.geom_type == "Polygon":
        exterior = [
            transformer.transform(x, y)
            for x, y in geom.exterior.coords
        ]
        interiors = [
            [transformer.transform(x, y) for x, y in interior.coords]
            for interior in geom.interiors
        ]
        return [exterior] + interiors
    raise ValueError(f"Unsupported geometry type: {geom.geom_type}")