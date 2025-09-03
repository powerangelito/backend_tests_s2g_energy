from pydantic import BaseModel
from typing import Optional

class ChargingStationBase(BaseModel):
    name: str
    location: str
    max_capacity_kw: float
    status: str

class ChargingStationCreate(ChargingStationBase):
    pass

class ChargingStationResponse(ChargingStationBase):
    id: int

    class Config:
        orm_mode = True

class UpdateStatus(BaseModel):
    status: str

# Agrega estas clases a tu archivo schemas.py
class Token(BaseModel):
    access_token: str
    token_type: str
    
class TokenData(BaseModel):
    username: Optional[str] = None