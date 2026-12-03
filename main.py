import os
from datetime import date
from typing import Optional
from fastapi import FastAPI, Depends, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import database, models, schemas, crud

models.Base.metadata.create_all(bind=database.engine)
app = FastAPI(title="DriveEase Pakistan - Car Rental", version="1.0.0")

os.makedirs("static/uploads", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Demo credentials: change these before deploying publicly.
ADMIN_KEY = os.getenv("DRIVEEASE_ADMIN_KEY", "driveease2024")
DURATION_MAP = {"12h": 12, "1d": 24, "2d": 48, "3d": 72, "4d": 96, "5d": 120, "6d": 144}
DURATION_LABELS = {"12h": "12 Hours", "1d": "1 Day", "2d": "2 Days", "3d": "3 Days",
                   "4d": "4 Days", "5d": "5 Days", "6d": "6 Days"}
CITIES = ["Karachi", "Lahore", "Islamabad", "Rawalpindi", "Faisalabad", "Multan", "Peshawar", "Quetta"]

def seed(db: Session):
    if crud.get_cars(db): return
    samples = [
        ("C-Class Executive","Mercedes-Benz","luxury","Lahore",5000,"auto","Petrol","Obsidian Black","https://images.unsplash.com/photo-1618843479313-40f8afb4b4d8?w=1000","Comfortable executive sedan for business and special occasions."),
        ("5 Series Luxury","BMW","luxury","Karachi",6000,"auto","Petrol","Alpine White","https://images.unsplash.com/photo-1555215695-3004980ad54e?w=1000","A refined luxury sedan with a sporty feel."),
        ("A6 Premium","Audi","luxury","Islamabad",5500,"auto","Petrol","Daytona Grey","https://images.unsplash.com/photo-1606664515524-ed2f786a0bd6?w=1000","Modern design and premium comfort."),
        ("ES 350 Luxury","Lexus","luxury","Lahore",4500,"auto","Hybrid","Pearl White","https://images.unsplash.com/photo-1593941707874-ef25b8b4a92b?w=1000","Quiet, comfortable and efficient luxury."),
        ("Range Rover Vogue","Land Rover","luxury","Karachi",8000,"auto","Diesel","Santorini Black","https://images.unsplash.com/photo-1627454822466-0b4c64e08c56?w=1000","Premium SUV for VIP travel."),
        ("Alto VXR","Suzuki","daily","Rawalpindi",800,"manual","Petrol","Solid White","https://images.unsplash.com/photo-1541899481282-d53bffe3c35d?w=1000","Economical choice for everyday city travel."),
        ("City 1.5L i-VTEC","Honda","daily","Lahore",1200,"auto","Petrol","Lunar Silver","https://images.unsplash.com/photo-1502877338535-766e1452684a?w=1000","Comfortable and fuel-efficient family sedan."),
        ("Corolla GLi","Toyota","daily","Karachi",1500,"auto","Petrol","Super White","https://images.unsplash.com/photo-1621007947382-bb3c3994e3fb?w=1000","Reliable sedan for family journeys."),
        ("Cultus VXL","Suzuki","daily","Faisalabad",900,"manual","Petrol","Pearl Red","https://images.unsplash.com/photo-1494976388531-d1058494cdd8?w=1000","Practical and affordable everyday car."),
        ("Civic Oriel","Honda","daily","Islamabad",1800,"auto","Petrol","White Pearl","https://images.unsplash.com/photo-1570733117311-d990c3816c47?w=1000","Sporty sedan with a comfortable cabin."),
    ]
    for name, brand, category, city, price, trans, fuel, color, image, desc in samples:
        crud.create_car(db, schemas.CarCreate(name=name, brand=brand, category=category, city=city,
            price_per_hour=price, seats=5, transmission=trans, fuel_type=fuel,
            color=color, image_url=image, description=desc))

@app.on_event("startup")
def startup():
    db = database.SessionLocal()
    try: seed(db)
    finally: db.close()

def render(request, template, **context):
    return templates.TemplateResponse(
        request=request,
        name=template,
        context={"request": request, **context}
    )

@app.get("/", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(database.get_db)):
    return render(request, "index.html",
        luxury_cars=crud.get_cars(db, category="luxury", available=True)[:3],
        daily_cars=crud.get_cars(db, category="daily", available=True)[:3],
        cities=CITIES, duration_labels=DURATION_LABELS)

@app.get("/cars", response_class=HTMLResponse)
def cars_page(request: Request, category: Optional[str] = None, city: Optional[str] = None,
              db: Session = Depends(database.get_db)):
    return render(request, "cars.html", cars=crud.get_cars(db, category=category, city=city),
                  cities=CITIES, selected_category=category, selected_city=city)

@app.get("/cars/{car_id}", response_class=HTMLResponse)
def car_detail(car_id: int, request: Request, db: Session = Depends(database.get_db)):
    car = crud.get_car(db, car_id)
    if not car: raise HTTPException(status_code=404, detail="Car not found")
    return render(request, "car_detail.html", car=car, cities=CITIES,
                  duration_map=DURATION_MAP, duration_labels=DURATION_LABELS, today=date.today().isoformat())

@app.post("/booking/create")
def create_booking(car_id: int = Form(...), customer_name: str = Form(...),
    customer_phone: str = Form(...), customer_cnic: str = Form(...),
    pickup_city: str = Form(...), pickup_address: str = Form(...),
    pickup_date: str = Form(...), duration_code: str = Form(...),
    db: Session = Depends(database.get_db)):
    car = crud.get_car(db, car_id)
    if not car or not car.available: raise HTTPException(404, "Car is not available")
    if duration_code not in DURATION_MAP: raise HTTPException(400, "Invalid rental duration")
    if not customer_name.strip() or not customer_phone.strip() or not customer_cnic.strip():
        raise HTTPException(400, "Please complete all customer details")
    hours = DURATION_MAP[duration_code]
    booking = crud.create_booking(db, schemas.BookingCreate(car_id=car_id,
        customer_name=customer_name.strip(), customer_phone=customer_phone.strip(),
        customer_cnic=customer_cnic.strip(), pickup_city=pickup_city,
        pickup_address=pickup_address.strip(), pickup_date=pickup_date,
        duration_hours=hours, total_price=car.price_per_hour*hours))
    return RedirectResponse(f"/checkout/{booking.id}", status_code=303)

@app.get("/checkout/{booking_id}", response_class=HTMLResponse)
def checkout(booking_id: int, request: Request, db: Session = Depends(database.get_db)):
    booking = crud.get_booking(db, booking_id)
    if not booking: raise HTTPException(404, "Booking not found")
    return render(request, "checkout.html", booking=booking, car=booking.car)

@app.post("/checkout/{booking_id}/pay")
def process_payment(booking_id: int, payment_method: str = Form(...),
    payment_ref: Optional[str] = Form(None), db: Session = Depends(database.get_db)):
    booking = crud.get_booking(db, booking_id)
    if not booking: raise HTTPException(404, "Booking not found")
    if payment_method not in {"jazzcash", "easypaisa", "card", "cash"}:
        raise HTTPException(400, "Invalid payment method")
    # This demo records the selected method only. It does not connect to a payment gateway.
    crud.update_payment(db, booking_id, payment_method, payment_ref, "Unpaid")
    return RedirectResponse(f"/payment-success/{booking_id}", status_code=303)

@app.get("/payment-success/{booking_id}", response_class=HTMLResponse)
def payment_success(booking_id: int, request: Request, db: Session = Depends(database.get_db)):
    booking = crud.get_booking(db, booking_id)
    if not booking: raise HTTPException(404, "Booking not found")
    return render(request, "payment_success.html", booking=booking, car=booking.car)

@app.get("/my-bookings", response_class=HTMLResponse)
def my_bookings_get(request: Request):
    return render(request, "my_bookings.html", bookings=None, searched=False, phone="")

@app.post("/my-bookings", response_class=HTMLResponse)
def my_bookings_post(request: Request, phone: str = Form(...), db: Session = Depends(database.get_db)):
    bookings = crud.get_bookings_by_phone(db, phone.strip())
    return render(request, "my_bookings.html", bookings=bookings, searched=True, phone=phone)

def check_admin(request: Request):
    return request.cookies.get("admin_key") == ADMIN_KEY

@app.get("/admin", response_class=HTMLResponse)
def admin_root(request: Request):
    if check_admin(request): return RedirectResponse("/admin/dashboard")
    return render(request, "admin/login.html", error="")

@app.post("/admin/login")
def admin_login(admin_key: str = Form(...)):
    if admin_key != ADMIN_KEY:
        return HTMLResponse("<h2>Incorrect admin password. <a href='/admin'>Try again</a></h2>", status_code=401)
    response = RedirectResponse("/admin/dashboard", status_code=303)
    response.set_cookie("admin_key", ADMIN_KEY, httponly=True, samesite="lax")
    return response

@app.post("/admin/logout")
def admin_logout():
    response = RedirectResponse("/admin", status_code=303)
    response.delete_cookie("admin_key")
    return response

@app.get("/admin/dashboard", response_class=HTMLResponse)
def admin_dashboard(request: Request, db: Session = Depends(database.get_db)):
    if not check_admin(request): return RedirectResponse("/admin")
    return render(request, "admin/dashboard.html", stats=crud.get_stats(db),
                  bookings=crud.get_bookings(db)[:10])

@app.get("/admin/cars", response_class=HTMLResponse)
def admin_cars(request: Request, db: Session = Depends(database.get_db)):
    if not check_admin(request): return RedirectResponse("/admin")
    return render(request, "admin/cars_manage.html", cars=crud.get_cars(db))

@app.get("/admin/cars/add", response_class=HTMLResponse)
def admin_add_car_get(request: Request):
    if not check_admin(request): return RedirectResponse("/admin")
    return render(request, "admin/add_car.html", cities=CITIES)

@app.post("/admin/cars/add")
def admin_add_car_post(request: Request, name: str = Form(...), brand: str = Form(...),
    category: str = Form(...), city: str = Form(...), price_per_hour: float = Form(...),
    seats: int = Form(5), transmission: str = Form("auto"), fuel_type: str = Form("Petrol"),
    color: str = Form("White"), image_url: str = Form(""), description: str = Form(""),
    db: Session = Depends(database.get_db)):
    if not check_admin(request): return RedirectResponse("/admin")
    item = schemas.CarCreate(name=name, brand=brand, category=category, city=city,
        price_per_hour=price_per_hour, seats=seats, transmission=transmission,
        fuel_type=fuel_type, color=color, image_url=image_url or None, description=description)
    crud.create_car(db, item)
    return RedirectResponse("/admin/cars", status_code=303)

@app.post("/admin/cars/{car_id}/toggle")
def admin_toggle_car(car_id: int, request: Request, db: Session = Depends(database.get_db)):
    if not check_admin(request): return RedirectResponse("/admin")
    car = crud.get_car(db, car_id)
    if car: crud.update_car(db, car_id, available=not car.available)
    return RedirectResponse("/admin/cars", status_code=303)

@app.post("/admin/cars/{car_id}/delete")
def admin_delete_car(car_id: int, request: Request, db: Session = Depends(database.get_db)):
    if not check_admin(request): return RedirectResponse("/admin")
    crud.delete_car(db, car_id)
    return RedirectResponse("/admin/cars", status_code=303)

@app.get("/admin/bookings", response_class=HTMLResponse)
def admin_bookings(request: Request, db: Session = Depends(database.get_db)):
    if not check_admin(request): return RedirectResponse("/admin")
    return render(request, "admin/bookings_manage.html", bookings=crud.get_bookings(db))

@app.post("/admin/bookings/{booking_id}/status")
def admin_update_booking(booking_id: int, request: Request, status: str = Form(...),
                         db: Session = Depends(database.get_db)):
    if not check_admin(request): return RedirectResponse("/admin")
    if status not in {"Pending", "Confirmed", "Cancelled", "Completed"}:
        raise HTTPException(400, "Invalid booking status")
    crud.update_booking_status(db, booking_id, status)
    return RedirectResponse("/admin/bookings", status_code=303)
