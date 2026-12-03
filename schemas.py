from pydantic import BaseModel, Field
from typing import Optional

class CarCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    brand: str = Field(min_length=1, max_length=80)
    category: str
    city: str
    price_per_hour: float = Field(gt=0)
    seats: int = Field(default=5, ge=1, le=20)
    transmission: str = "auto"
    fuel_type: str = "Petrol"
    color: str = "White"
    image_url: Optional[str] = None
    description: Optional[str] = None

class BookingCreate(BaseModel):
    car_id: int
    customer_name: str
    customer_phone: str
    customer_cnic: str
    pickup_city: str
    pickup_address: str
    pickup_date: str
    duration_hours: int
    total_price: float
