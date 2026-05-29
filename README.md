# Crime Hotspot Detection Using AI/ML

Full-stack crime hotspot dashboard with a Python Flask backend and an HTML/CSS/JavaScript frontend using Google Maps.

## Features

- Crime hotspots shown on Google Maps with three risk colors:
  - Green: low crime rate
  - Yellow: medium crime rate
  - Red: high crime rate
- Live crime feed simulation from the backend.
- Hotspot click and hover details with district, taluk, crime type, description, and risk score.
- AI/ML-style hotspot model that groups nearby incidents and scores risk.
- Source-to-destination routing with:
  - Shortest route
  - Safest route based on hotspot exposure
- Dataset-ready structure for Karnataka crime incidents.

## Dataset

Recommended dataset direction for India/Karnataka:

- Use official police records, NCRB reports, Karnataka State Police public data, city open-data portals, or a verified Kaggle India crime dataset.
- The app includes a small Karnataka CSV sample and generated district/taluk coverage so the project runs immediately across the state.
- For a stronger final submission, replace the sample file with real Karnataka records. Keep these columns:

```text
date,primary_type,description,latitude,longitude
```

## Project Structure

```text
backend/
  app.py
  ml_model.py
  data/crime_sample.csv
frontend/
  index.html
  styles.css
  app.js
requirements.txt
```

## Step By Step: What To Do Now

1. Install Python 3.10 or newer.

2. Open this folder in a terminal:

```bash
cd "C:\Users\admin\Documents\crime hotspot detection"
```

3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate it on Windows PowerShell:

```bash
.\.venv\Scripts\Activate.ps1
```

5. Install backend packages:

```bash
pip install -r requirements.txt
```

6. Get a Google Maps JavaScript API key from Google Cloud Console. Enable:

- Maps JavaScript API
- Places API
- Directions API

7. Start the backend:

```bash
python backend/app.py
```

8. Open the app in your browser:

```text
http://127.0.0.1:5000
```

9. Paste your Google Maps API key into the setup field on the page and click Load Map. The map opens centered on Karnataka.

10. Enter source and destination, then click Find Routes.

## Notes For Final Presentation

- The current live feature simulates incoming incidents every few seconds from the backend. In a real deployment, connect `/api/live-crimes` to a police API, emergency feed, or scheduled data refresh.
- The model uses pure Python spatial clustering and risk scoring, so the project runs without heavy ML package installation.
- Hotspot route safety is calculated by measuring how close a route passes to red/yellow/green hotspots.
