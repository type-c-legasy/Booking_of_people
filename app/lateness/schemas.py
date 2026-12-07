from pydantic import BaseModel

class SCheckIn(BaseModel):
    employee_id: int
    latitude: float
    longitude: float
