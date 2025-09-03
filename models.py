from sqlalchemy import Column, Integer, String, Float, Boolean
from database import Base

class ChargingStation(Base):
    __tablename__ = "charging_stations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    location = Column(String)
    max_capacity_kw = Column(Float)
    status = Column(String) # 'active' o 'inactive'