"""API minima del portal de disponibilidad de horas medicas.

Todos los datos son FICTICIOS: no existen nombres, RUT ni datos clinicos.
"""
import logging
import os
from datetime import datetime, timezone

from flask import Flask, jsonify, request

APP_VERSION = "1.0.0"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

app = Flask(__name__)

# Horas medicas ficticias (sin datos personales).
APPOINTMENTS = [
    {"id": 1, "specialty": "Medicina General", "center": "Centro Norte", "date": "2027-01-11", "time": "08:30", "status": "disponible"},
    {"id": 2, "specialty": "Medicina General", "center": "Centro Sur", "date": "2027-01-11", "time": "10:00", "status": "reservada"},
    {"id": 3, "specialty": "Pediatría", "center": "Centro Norte", "date": "2027-01-11", "time": "09:15", "status": "disponible"},
    {"id": 4, "specialty": "Pediatría", "center": "Centro Oriente", "date": "2027-01-12", "time": "11:45", "status": "disponible"},
    {"id": 5, "specialty": "Ginecología", "center": "Centro Sur", "date": "2027-01-12", "time": "15:00", "status": "disponible"},
    {"id": 6, "specialty": "Traumatología", "center": "Centro Oriente", "date": "2027-01-13", "time": "08:00", "status": "reservada"},
    {"id": 7, "specialty": "Traumatología", "center": "Centro Norte", "date": "2027-01-13", "time": "12:30", "status": "disponible"},
    {"id": 8, "specialty": "Oftalmología", "center": "Centro Sur", "date": "2027-01-14", "time": "16:15", "status": "disponible"},
    {"id": 9, "specialty": "Dermatología", "center": "Centro Oriente", "date": "2027-01-14", "time": "10:30", "status": "disponible"},
    {"id": 10, "specialty": "Dermatología", "center": "Centro Norte", "date": "2027-01-15", "time": "14:00", "status": "reservada"},
]


@app.get("/api/health")
def health():
    """Estado del servicio, usado por healthchecks y por el frontend."""
    return jsonify(
        status="ok",
        service="api",
        version=APP_VERSION,
        environment=os.getenv("APP_ENV", "local"),
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@app.get("/api/appointments")
def appointments():
    """Lista de horas ficticias. Filtros opcionales: ?specialty= y ?status="""
    specialty = request.args.get("specialty")
    status = request.args.get("status")

    results = APPOINTMENTS
    if specialty:
        results = [a for a in results if a["specialty"].lower() == specialty.lower()]
    if status:
        results = [a for a in results if a["status"] == status.lower()]

    return jsonify(
        portal=os.getenv("PORTAL_NAME", "Red Ambulatoria Demo"),
        total=len(results),
        specialties=sorted({a["specialty"] for a in APPOINTMENTS}),
        appointments=results,
    )


@app.errorhandler(404)
def not_found(_error):
    app.logger.warning("Ruta no encontrada: %s %s", request.method, request.path)
    return jsonify(error="not_found", path=request.path), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
