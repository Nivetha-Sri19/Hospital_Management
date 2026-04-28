import pytest


def test_list_doctors_empty(client):
    response = client.get("/api/doctors")
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0


def test_list_doctors_pagination(client):
    response = client.get("/api/doctors?page=1&page_size=5")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert data["page"] == 1
    assert data["page_size"] == 5


def test_get_doctor_not_found(client):
    response = client.get("/api/doctors/999")
    assert response.status_code == 404
