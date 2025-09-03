# s2g_energy/backend/database.py

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# URL de la base de datos, usando las credenciales del docker-compose.yml
SQLALCHEMY_DATABASE_URL = "postgresql://user:password@db:5432/s2g_energy"

# Crear la instancia del motor de la base de datos
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# Crear la clase de sesión
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Declarar la base para los modelos
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()