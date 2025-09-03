# main.py
from datetime import datetime, timedelta
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from passlib.context import CryptContext
from apscheduler.schedulers.asyncio import AsyncIOScheduler

import models, schemas, database

from database import engine

# -----------------
# Configuración Inicial
# -----------------

# Crear la base de datos y las tablas
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Define los orígenes permitidos. El puerto 3000 es el de tu frontend.
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

# Agrega el middleware de CORS a tu aplicación
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependencia para la sesión de la base de datos
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -----------------
# Autenticación JWT
# -----------------

SECRET_KEY = "s2g_energy_backend_test_key_secret_123456"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Credenciales hardcoded para la prueba
HARDCODED_USERS = {
    "admin": {
        "username": "admin",
        "hashed_password": "$2b$12$/NX.gog3MQYvyFwPqFkULe0sHh8SYzjrTFxiameCduNtILz9tztDK"  # Hash corregido para "password"
    }
}

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Funciones de autenticación
def get_user(db_users: dict, username: str):
    return db_users.get(username)

def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        # Opcional: buscar el usuario en la base de datos, aunque en este caso es hardcoded
    except JWTError:
        raise credentials_exception
    
    user = get_user(HARDCODED_USERS, username)
    if user is None:
        raise credentials_exception
    
    return user["username"]

# Endpoint de inicio de sesión para obtener el token
@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = get_user(HARDCODED_USERS, form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# -----------------
# Funcionalidades de Estaciones de Carga
# -----------------

# Registrar una nueva estación
@app.post("/stations/", response_model=schemas.ChargingStationResponse, status_code=status.HTTP_201_CREATED)
def create_station(
    station: schemas.ChargingStationCreate, 
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    db_station = models.ChargingStation(**station.dict())
    db.add(db_station)
    db.commit()
    db.refresh(db_station)
    return db_station

# Consultar la lista de estaciones
@app.get("/stations/", response_model=list[schemas.ChargingStationResponse])
def get_stations(
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    stations = db.query(models.ChargingStation).all()
    return stations

# Actualizar el estado de una estación
@app.put("/stations/{station_id}", response_model=schemas.ChargingStationResponse)
def update_station_status(
    station_id: int, 
    new_status: schemas.UpdateStatus, 
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    db_station = db.query(models.ChargingStation).filter(models.ChargingStation.id == station_id).first()
    if db_station is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Station not found")
    
    db_station.status = new_status.status
    db.commit()
    db.refresh(db_station)
    return db_station

# -----------------
# Endpoint para visualizaciones con filtros
# -----------------

@app.get("/data/visualizations/")
def get_visualization_data(
    db: Session = Depends(get_db),
    status: Optional[str] = None,
    location: Optional[str] = None,
    min_capacity: Optional[float] = None,
    max_capacity: Optional[float] = None,
    current_user: str = Depends(get_current_user)
):
    query = db.query(models.ChargingStation)

    if status:
        query = query.filter(models.ChargingStation.status == status)
    
    if location:
        query = query.filter(models.ChargingStation.location.ilike(f"%{location}%"))
    
    if min_capacity:
        query = query.filter(models.ChargingStation.max_capacity_kw >= min_capacity)
    
    if max_capacity:
        query = query.filter(models.ChargingStation.max_capacity_kw <= max_capacity)

    stations = query.all()
    
    # Formatear los datos para la gráfica
    data = {
        "labels": [station.name for station in stations],
        "datasets": [
            {
                "label": "Capacidad (kW)",
                "data": [station.max_capacity_kw for station in stations],
                "backgroundColor": "rgba(54, 162, 235, 0.6)",
            }
        ],
    }
    return data

# -----------------
# Tarea Programada con APScheduler
# -----------------

scheduler = AsyncIOScheduler()

async def change_station_status_job(station_id: int, new_status: str):
    db = next(get_db())
    try:
        db_station = db.query(models.ChargingStation).filter(models.ChargingStation.id == station_id).first()
        if db_station:
            db_station.status = new_status
            db.commit()
            print(f"Estado de la estación {station_id} cambiado a '{new_status}'")
    finally:
        db.close()

# Endpoint para programar el cambio de estado
@app.post("/stations/{station_id}/schedule_status_change")
async def schedule_status_change(
    station_id: int, 
    new_status: str, 
    delay_minutes: int,
    current_user: str = Depends(get_current_user)
):
    run_time = datetime.utcnow() + timedelta(minutes=delay_minutes)
    scheduler.add_job(
        change_station_status_job, 
        'date', 
        run_date=run_time,
        args=[station_id, new_status]
    )
    return {"message": f"Cambio de estado programado para la estación {station_id} en {delay_minutes} minutos."}

@app.on_event("startup")
async def startup_event():
    if not scheduler.running:
        scheduler.start()

@app.on_event("shutdown")
def shutdown_event():
    scheduler.shutdown()