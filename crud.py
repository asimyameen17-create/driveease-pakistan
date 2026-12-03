from sqlalchemy.orm import Session
from typing import Optional
import models, schemas

def get_cars(db: Session, category=None, city=None, available=None):
    q = db.query(models.Car)
    if category: q = q.filter(models.Car.category == category)
    if city: q = q.filter(models.Car.city == city)
    if available is not None: q = q.filter(models.Car.available == available)
    return q.order_by(models.Car.id).all()

def get_car(db: Session, car_id: int):
    return db.query(models.Car).filter(models.Car.id == car_id).first()

def create_car(db: Session, car_in: schemas.CarCreate):
    data = car_in.model_dump() if hasattr(car_in, "model_dump") else car_in.dict()
    car = models.Car(**data)
    db.add(car); db.commit(); db.refresh(car)
    return car

def update_car(db: Session, car_id: int, **kwargs):
    car = get_car(db, car_id)
    if not car: return None
    for key, value in kwargs.items(): setattr(car, key, value)
    db.commit(); db.refresh(car)
    return car

def delete_car(db: Session, car_id: int):
    car = get_car(db, car_id)
    if not car: return False
    db.delete(car); db.commit()
    return True

def get_bookings(db: Session, status=None):
    q = db.query(models.Booking)
    if status: q = q.filter(models.Booking.status == status)
    return q.order_by(models.Booking.id.desc()).all()

def get_booking(db: Session, booking_id: int):
    return db.query(models.Booking).filter(models.Booking.id == booking_id).first()

def create_booking(db: Session, booking_in: schemas.BookingCreate):
    data = booking_in.model_dump() if hasattr(booking_in, "model_dump") else booking_in.dict()
    booking = models.Booking(**data)
    db.add(booking); db.commit(); db.refresh(booking)
    return booking

def update_booking_status(db: Session, booking_id: int, status: str):
    booking = get_booking(db, booking_id)
    if not booking: return None
    booking.status = status; db.commit(); db.refresh(booking)
    return booking

def update_payment(db: Session, booking_id: int, method: str, ref: Optional[str], status: str):
    booking = get_booking(db, booking_id)
    if not booking: return None
    booking.payment_method = method
    booking.payment_ref = ref
    booking.payment_status = status
    if status == "Paid": booking.status = "Confirmed"
    db.commit(); db.refresh(booking)
    return booking

def get_bookings_by_phone(db: Session, phone: str):
    return (db.query(models.Booking)
            .filter(models.Booking.customer_phone == phone)
            .order_by(models.Booking.id.desc()).all())

def get_stats(db: Session):
    total_cars = db.query(models.Car).count()
    total_bookings = db.query(models.Booking).count()
    pending = db.query(models.Booking).filter(models.Booking.status == "Pending").count()
    paid = db.query(models.Booking).filter(models.Booking.payment_status == "Paid").all()
    return {"total_cars": total_cars, "total_bookings": total_bookings,
            "pending_bookings": pending, "total_revenue": sum(b.total_price for b in paid)}
