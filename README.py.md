# Student Performance AI Website

A beginner-friendly Flask project with student registration/login, a dashboard, score entry, a chart, and a machine-learning performance estimate.

## Features
- Student registration and login (passwords are hashed)
- Individual student dashboard
- Attendance, exam, assignment, and project scores (0–100)
- Random Forest regression demo that predicts an estimated performance score
- SQLite database stores student accounts and latest performance records
- Responsive dashboard chart

## Run locally (Windows)
1. Install Python 3.10 or newer.
2. Extract this project ZIP and open the extracted folder in VS Code.
3. Open Terminal in that folder and run:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python app.py
   ```
4. Open `http://127.0.0.1:5000` in your browser.
5. Register a student account and enter performance scores.

## Run locally (macOS/Linux)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Important notes
- The model currently trains on generated synthetic sample data so the project works immediately. Its output is a demonstration, not a validated academic prediction.
- For a meaningful model, train and test it on an appropriate historical dataset with permission, remove identifying information, check for bias, and evaluate MAE/RMSE/R². Do not use predictions alone for grades, admissions, discipline, or other high-impact decisions.
- Before deployment, set a strong `SECRET_KEY`, turn off Flask debug mode, use HTTPS, and add CSRF protection, rate limiting, account recovery, and appropriate privacy controls.
- This starter app stores the latest performance submission for each student view; each save is retained as a new record in the database.
