# s2g_energy/backend/initial_data.py

from datetime import datetime
from sqlalchemy.orm import Session
import models, database

def create_initial_data(db: Session):
    """
    Inserta datos de estaciones de carga de ejemplo en la base de datos.
    """
    # Verifica si ya existen estaciones para no duplicar datos
    existing_stations = db.query(models.ChargingStation).first()
    if existing_stations:
        print("La base de datos ya contiene datos. Omitiendo la carga inicial.")
        return

    # Datos de ejemplo
    stations = [
        models.ChargingStation(
            name="Estación Central",
            location="Avenida Principal",
            max_capacity_kw=150.0,
            status="activo"
        ),
        models.ChargingStation(
            name="Estación Norte",
            location="Zona Industrial",
            max_capacity_kw=250.0,
            status="inactivo"
        ),
        models.ChargingStation(
            name="Estación Sur",
            location="Centro Comercial",
            max_capacity_kw=100.0,
            status="activo"
        )
    ]
    
    db.add_all(stations)
    db.commit()
    print("Datos iniciales de estaciones de carga creados exitosamente.")

if __name__ == "__main__":
    db = next(database.get_db())
    try:
        create_initial_data(db)
    finally:
        db.close()