# Field Boundary Validator

A FastAPI microservice that validates GeoJSON field boundaries uploaded by farmers 
to John Deere's Operations Center platform.

## The Problem

When a farmer draws a field boundary on a map, that boundary gets uploaded as a 
GeoJSON polygon. Before it can be used for planting plans, variable rate 
prescriptions, or yield maps, the platform needs to verify three things:

1. The polygon doesn't cross itself (a self-intersecting boundary is geometrically 
   meaningless and will break downstream calculations)
2. It covers at least 1 acre (smaller boundaries are almost always user error)
3. It uses WGS84 coordinates (EPSG:4326) — the standard GPS coordinate system 
   that GeoJSON requires

If any check fails, the API returns a descriptive error telling the farmer exactly 
what's wrong. If all checks pass, it returns the cleaned boundary, real-world 
acreage, and the centroid of the field.

## Tech Stack

- **FastAPI** — API framework
- **Shapely** — geometry validation and centroid calculation
- **geojson-pydantic** — GeoJSON parsing and schema validation
- **pyproj** — coordinate system projection for accurate acreage calculation
- **pytest** — test suite

## Why pyproj for acreage?

GeoJSON coordinates are in degrees (longitude/latitude), not meters. Running 
`.area` on a raw GeoJSON polygon gives you degrees-squared — a unit that means 
nothing in the real world. pyproj projects the coordinates into an equal-area 
coordinate system (EPSG:6933) before calculating area, so the result is accurate 
regardless of where on Earth the field is located.

## Project Structure
field-boundary-validator/

├── main.py              # FastAPI app and /validate endpoint

├── validator.py         # Three validation functions

├── schemas.py           # Pydantic request and response models

├── sample_field.json    # Test GeoJSON polygon

├── test_validator.py    # pytest test suite

└── requirements.txt     # Dependencies

## Setup

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/field-boundary-validator.git
cd field-boundary-validator

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn main:app --reload
```

## API

### POST /validate

Accepts a GeoJSON Feature with a Polygon geometry. Returns validation result, 
acreage, and centroid.

**Request body:**
```json
{
  "type": "Feature",
  "geometry": {
    "type": "Polygon",
    "coordinates": [
      [
        [-93.65, 42.03],
        [-93.64, 42.03],
        [-93.64, 42.02],
        [-93.65, 42.02],
        [-93.65, 42.03]
      ]
    ]
  },
  "properties": {}
}
```

**Success response:**
```json
{
  "valid": true,
  "errors": [],
  "area_acres": 227.3,
  "centroid": {
    "lon": -93.645,
    "lat": 42.025
  }
}
```

**Failure response:**
```json
{
  "valid": false,
  "errors": [
    "Field boundary is self-intersecting or invalid: Ring Self-intersection at or near point 0.5 0.5"
  ],
  "area_acres": null,
  "centroid": null
}
```

### GET /health

Returns `{"status": "ok"}`. Used for uptime monitoring.

## Interactive Docs

With the server running, visit `http://localhost:8000/docs` for the auto-generated 
Swagger UI where you can test the API directly in the browser.

## Running Tests

```bash
pytest test_validator.py -v
```

Four test cases cover: a valid Iowa farm field, a self-intersecting bowtie polygon, 
a polygon too small to be a real field, and a polygon with an invalid coordinate 
system declaration.

## John Deere Context

Operations Center processes thousands of field boundary uploads per day. An invalid 
boundary that makes it through validation causes silent failures downstream — wrong 
prescription maps, inaccurate yield calculations, and broken machine guidance paths. 
Catching these at the API layer, before they touch any downstream system, is exactly 
what the platform team does at scale.
