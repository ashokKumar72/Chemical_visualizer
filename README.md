# Chemical Equipment Parameter Visualizer

## Project Overview
Hybrid Web + Desktop app for analyzing and visualizing chemical equipment data from CSV files.

## Folder Structure
- `backend/` - Django backend + API
- `web_frontend/` - React.js frontend
- `desktop_frontend/` - PyQt5 desktop app
- `sample_equipment_data.csv` - Example CSV file

## How to Run

### 1. Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate   # (Linux/Mac) or venv\Scripts\activate (Windows)
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
