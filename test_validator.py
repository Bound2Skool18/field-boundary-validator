import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

VALID_FIELD = {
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

SELF_INTERSECTING_FIELD = {
    "type": "Feature",
    "geometry": {
        "type": "Polygon",
        "coordinates": [
            [
                [0.0, 0.0],
                [1.0, 1.0],
                [0.0, 1.0],
                [1.0, 0.0],
                [0.0, 0.0]
            ]
        ]
    },
    "properties": {}
}

TOO_SMALL_FIELD = {
    "type": "Feature",
    "geometry": {
        "type": "Polygon",
        "coordinates": [
            [
                [-93.6500, 42.0300],
                [-93.6499, 42.0300],
                [-93.6499, 42.0299],
                [-93.6500, 42.0299],
                [-93.6500, 42.0300]
            ]
        ]
    },
    "properties": {}
}

BAD_CRS_FIELD = {
    "type": "Feature",
    "crs": {
        "type": "name",
        "properties": {
            "name": "EPSG:3857"
        }
    },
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


def test_valid_field():
    response = client.post("/validate", json=VALID_FIELD)
    assert response.status_code == 200
    data = response.json()
    assert data["valid"] is True
    assert data["errors"] == []
    assert data["area_acres"] == 227.3
    assert "centroid" in data
    print(f"\n✓ Valid field passed: {data['area_acres']} acres")


def test_self_intersecting_field():
    response = client.post("/validate", json=SELF_INTERSECTING_FIELD)
    assert response.status_code == 200
    data = response.json()
    assert data["valid"] is False
    assert len(data["errors"]) > 0
    assert "self-intersecting" in data["errors"][0].lower() or "invalid" in data["errors"][0].lower()
    print(f"\n✓ Self-intersection caught: {data['errors'][0]}")


def test_too_small_field():
    response = client.post("/validate", json=TOO_SMALL_FIELD)
    assert response.status_code == 200
    data = response.json()
    assert data["valid"] is False
    assert len(data["errors"]) > 0
    assert "too small" in data["errors"][0].lower()
    print(f"\n✓ Small field caught: {data['errors'][0]}")


def test_bad_crs_field():
    response = client.post("/validate", json=BAD_CRS_FIELD)
    assert response.status_code == 200
    data = response.json()
    assert data["valid"] is False
    assert len(data["errors"]) > 0
    assert "crs" in data["errors"][0].lower() or "invalid" in data["errors"][0].lower()
    print(f"\n✓ Bad CRS caught: {data['errors'][0]}")