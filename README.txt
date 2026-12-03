DRIVEEASE PAKISTAN - CAR RENTAL PROJECT

REQUIREMENTS
- Python 3.10+
- VS Code (optional)

RUN ON WINDOWS
1. Extract driveease_project.zip.
2. Open the extracted driveease_project folder in VS Code.
3. Open Terminal > New Terminal.
4. Create virtual environment:
   py -m venv .venv
5. Activate it in PowerShell:
   .venv\Scripts\Activate.ps1
   If PowerShell blocks activation, run:
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .venv\Scripts\Activate.ps1
6. Install dependencies:
   pip install -r requirements.txt
7. Start the website:
   python run.py
8. Open:
   http://127.0.0.1:8001

ADMIN
- Open http://127.0.0.1:8001/admin
- Demo password: driveease2024
- Before putting the site online, set the DRIVEEASE_ADMIN_KEY environment variable to a strong secret and use real authentication.

FEATURES
- Home page and car catalogue
- Filter cars by city and category
- Car detail and rental booking form
- Checkout and demo payment method selection
- Booking lookup by phone
- Admin dashboard, car management and booking status management
- SQLite database is created automatically as driveease.db

IMPORTANT
- Payment is DEMO ONLY. JazzCash, Easypaisa and card are not connected to payment gateways.
- No customer identity or phone verification is implemented.
- The admin login is a simple student-project demonstration, not production-grade security.
- The first run automatically adds sample cars.
