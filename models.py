import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Car(Base):
    __tablename__ = "cars"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    brand = Column(String, nullable=False)
    category = Column(String, nullable=False)
    city = Column(String, nullable=False)
    price_per_hour = Column(Float, nullable=False)
    seats = Column(Integer, default=5)
    transmission = Column(String, default="auto")
    fuel_type = Column(String, default="Petrol")
    color = Column(String, default="White")
    image_url = Column(String, nullable=True)
    available = Column(Boolean, default=True)
    description = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    bookings = relationship("Booking", back_populates="car", cascade="all, delete-orphan")

class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    car_id = Column(Integer, ForeignKey("cars.id"), nullable=False)
    customer_name = Column(String, nullable=False)
    customer_phone = Column(String, nullable=False)
    customer_cnic = Column(String, nullable=False)
    pickup_city = Column(String, nullable=False)
    pickup_address = Column(String, nullable=False)
    pickup_date = Column(String, nullable=False)
    duration_hours = Column(Integer, nullable=False)
    total_price = Column(Float, nullable=False)
    status = Column(String, default="Pending")
    payment_method = Column(String, default="cash")
    payment_status = Column(String, default="Unpaid")
    payment_ref = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    car = relationship("Car", back_populates="bookings")
