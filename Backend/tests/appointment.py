import pytest
from datetime import datetime, timedelta


def test_list_appointments_unauthorized(client):
    response = client.get("/api/appointments")
    assert response.status_code == 401


def test_list_appointments_empty(client, auth_headers):
    response = client.get("/api/appointments", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []


def test_create_appointment_no_doctor(client, auth_headers):
    future_time = (datetime.utcnow() + timedelta(days=1)).isoformat()
    response = client.post(
        "/api/appointments",
        json={
            "doctor_id": 999,
            "scheduled_time": future_time,
            "reason": "Checkup"
        },
        headers=auth_headers
    )
    assert response.status_code == 404
