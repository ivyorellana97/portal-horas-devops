import re

import pytest

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_health_responde_ok(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "ok"
    assert data["service"] == "api"


def test_appointments_devuelve_lista(client):
    response = client.get("/api/appointments")
    assert response.status_code == 200
    data = response.get_json()
    assert data["total"] == len(data["appointments"])
    assert data["total"] > 0
    campos = {"id", "specialty", "center", "date", "time", "status"}
    for hora in data["appointments"]:
        assert set(hora.keys()) == campos


def test_appointments_filtra_por_especialidad(client):
    response = client.get("/api/appointments?specialty=Pediatría")
    data = response.get_json()
    assert data["total"] == 2
    assert all(h["specialty"] == "Pediatría" for h in data["appointments"])


def test_appointments_filtra_por_estado(client):
    response = client.get("/api/appointments?status=disponible")
    data = response.get_json()
    assert all(h["status"] == "disponible" for h in data["appointments"])


def test_datos_no_contienen_informacion_personal(client):
    """Control de privacidad: la respuesta no debe incluir RUT ni campos personales."""
    response = client.get("/api/appointments")
    texto = response.get_data(as_text=True).lower()
    for campo in ("rut", "patient", "paciente", "nombre", "diagnos"):
        assert campo not in texto
    assert not re.search(r"\d{1,2}\.?\d{3}\.?\d{3}-[\dk]", texto)


def test_ruta_inexistente_devuelve_404(client):
    response = client.get("/api/no-existe")
    assert response.status_code == 404
    assert response.get_json()["error"] == "not_found"
