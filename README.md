# TIME4U — AI Delivery Time Prediction and Intelligence Platform

**Predict Smarter. Deliver Faster.**

TIME4U turns the supplied delivery-time prediction project into a local, single-user logistics intelligence workspace. It preserves the original XGBoost model and preprocessing artifacts, adds a FastAPI service and SQLite prediction history, and provides a responsive React dashboard.

Web URL: https://time4u-frontend.onrender.com/

> **Prediction integrity:** TIME4U displays model estimates only. The supplied project does not contain actual delivery outcomes or a reproducible evaluation dataset. No accuracy, MAE, RMSE, on-time delivery rate, or causal claims are made.

## Features

- Original supplied XGBoost JSON model, fitted StandardScaler, and serialized 21-feature training column list.
- Validated prediction endpoint with the original request field names and category values.
- Feature-schema alignment and Festival-to-`Festival_Yes` encoding matching the persisted training schema.
- SQLite storage for successful predictions and complete input snapshots.
- Overview dashboard with KPIs and charts derived only from stored predictions.
- Prediction workspace, history search/filter/sort/pagination, analytics filters, and model health.
- Native XGBoost feature importance (not SHAP and not a per-prediction explanation).
- CSV export for all/filtered history and individual records; PDF prediction reports.
- Dark-first theme with a complete light theme and persisted local display preferences.
- Responsive React + TypeScript frontend.

## Technology

**Frontend:** React 18, Vite, TypeScript, Tailwind CSS, React Router, Lucide React, Recharts, Framer Motion, React Hook Form, Zod, Axios, date-fns.

**Backend:** Python, FastAPI, Pydantic v2, Pandas, NumPy, XGBoost, scikit-learn, Joblib, SQLAlchemy, SQLite, ReportLab.

## Project architecture

```text
TIME4U/
├── backend/
│   ├── app/
│   │   ├── api/routes/       # Prediction, analytics and export routes
│   │   ├── core/             # Environment configuration
│   │   ├── database/         # SQLAlchemy engine and records
│   │   ├── ml/               # Original model loading and preprocessing
│   │   ├── schemas/          # Pydantic request validation
│   │   ├── services/         # Prediction persistence and analytics
│   │   └── main.py
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── services/         # Central API client
│   │   ├── types.ts
│   │   ├── App.tsx           # Routed pages and reusable UI
│   │   └── styles.css        # TIME4U design system
│   ├── package.json
│   └── vite.config.ts
├── models/                   # Original supplied artifacts; retained intact
├── original_project/         # Backup copies of original source and frontend
├── docs/
├── reports/
├── run-time4u.ps1
└── README.md
```

## Model compatibility and preprocessing

The original backend loads `models/xgb_model.json`. Inspection confirmed:

- `models/feature_columns.pkl` contains 21 ordered features.
- The XGBoost JSON model expects 21 features and exposes the same feature order.
- The fitted `StandardScaler` expects 21 features.
- The model, scaler, and serialized feature list are loaded once at application startup.
- The original model is not retrained or overwritten.

The persisted feature list includes `Festival_Yes`. The old backend one-hot encoded a Boolean `Festival` column, which would create `Festival_True` and silently leave the persisted `Festival_Yes` column at zero. TIME4U explicitly maps `Festival=True` to `Festival_Yes=1` and `False` to `0`, then aligns the remaining categorical columns to the saved training feature list. The original schema uses baseline categories for Buffet, bicycle, Metropolitian, and Cloudy; these are represented by the absence of their one-hot columns.

The app rejects unsupported categories and invalid/non-finite inputs. It rejects non-positive, NaN, or infinite model outputs rather than saving them.

**Artifact files retained:** `xgb_model.json`, `standard_scaler.pkl`, `feature_columns.pkl`, plus the alternative model candidates from the original archive. The active inference service uses the JSON model because that is what the original backend used.

## Installation — Windows PowerShell

### Prerequisites

- Python 3.10–3.12 recommended (the original scaler was serialized with scikit-learn 1.6.1).
- Node.js 20 or newer and npm.
- The model artifacts in the top-level `models/` directory.

### Backend

```powershell
cd TIME4U\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:TIME4U_MODEL_DIR = "..\models"
$env:TIME4U_DATABASE_URL = "sqlite:///./time4u.db"
$env:TIME4U_CORS_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"
uvicorn app.main:app --reload
```

The API runs at `http://127.0.0.1:8000`. Interactive OpenAPI docs are at `http://127.0.0.1:8000/docs`.

### Frontend

Open a second PowerShell terminal:

```powershell
cd TIME4U\frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

If the API is hosted elsewhere, create `frontend/.env.local`:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Restart Vite after changing environment variables.

### Start both services

From the project root, run:

```powershell
.\run-time4u.ps1
```

The script opens separate PowerShell windows and installs dependencies if needed. For repeat use, activate the existing virtual environment instead of recreating it.

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `TIME4U_MODEL_DIR` | `../models` resolved from project root | Model artifact directory |
| `TIME4U_DATABASE_URL` | `sqlite:///./time4u.db` | SQLAlchemy database URL |
| `TIME4U_CORS_ORIGINS` | localhost Vite origins | Comma-separated explicit CORS allowlist |
| `VITE_API_URL` | `http://127.0.0.1:8000` | Frontend API base URL |

For local use, SQLite tables are initialized automatically at startup. Runtime database files are ignored by Git.

## API reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API identity and status |
| GET | `/health` | Application health |
| GET | `/health/model` | Model artifact readiness |
| GET | `/model/importance` | Native XGBoost feature importance |
| POST | `/predict` | Run model prediction and persist successful result |
| GET | `/predictions` | Filtered, sorted, paginated history |
| GET | `/predictions/{id}` | Retrieve one saved record |
| DELETE | `/predictions/{id}` | Delete one saved record |
| DELETE | `/predictions` | Clear prediction history |
| GET | `/analytics/overview` | Filtered KPIs |
| GET | `/analytics/distribution` | Category counts |
| GET | `/analytics/trends` | Daily prediction counts and means |
| GET | `/analytics/breakdowns` | Category averages, hourly patterns and distance scatter data |
| GET | `/export/csv` | Export filtered prediction history |
| GET | `/export/csv/{id}` | Export one prediction |
| GET | `/export/pdf/{id}` | Generate a PDF report |

### Prediction request

The endpoint uses the original field names:

```json
{
  "Delivery_person_Age": 28,
  "Delivery_person_Ratings": 4,
  "distance_km": 5.0,
  "order_hour": 19,
  "Weatherconditions": "Sunny",
  "Road_traffic_density": "Medium",
  "Vehicle_condition": 2,
  "Type_of_order": "Meal",
  "Type_of_vehicle": "motorcycle",
  "multiple_deliveries": 1,
  "Festival": false,
  "City": "Metropolitian"
}
```

A successful response contains the database ID, the model's numeric prediction, an estimated arrival clock time, timestamp, and estimate disclaimer.

Supported categories:

- Traffic: `Low`, `Medium`, `High`, `Jam`
- Weather: `Fog`, `Stormy`, `Cloudy`, `Sandstorms`, `Windy`, `Sunny`
- Order: `Snack`, `Meal`, `Drinks`, `Buffet`
- Vehicle: `motorcycle`, `scooter`, `electric_scooter`, `bicycle`
- City: `Metropolitian`, `Urban`, `Semi-Urban`

## Testing

From `backend/`:

```powershell
.\.venv\Scripts\Activate.ps1
pytest -q
```

Tests cover model loading, the 21-column transformation, real inference, validation failures, history persistence/retrieval/filtering, deletion, analytics, CSV and PDF exports, and health endpoints.

Frontend production build:

```powershell
cd frontend
npm install
npm run build
```

## Limitations and honest interpretation

- This is a clearly documented local/single-user workspace; authentication and multi-tenant access control are not included.
- Arrival time is calculated from the selected order hour and the model's predicted duration. It is an estimate, not live route ETA.
- The route illustration is decorative and does not use a maps or routing provider.
- The analytics summarize saved predictions, not completed deliveries.
- No ground-truth outcome dataset was supplied, so predictive accuracy and delivery performance cannot be measured here.
- Feature importance is the native XGBoost estimator property. It is global and model-specific, not causal and not a SHAP explanation.
- The serialized scaler carries a scikit-learn version marker. Use the pinned `scikit-learn==1.6.1` runtime for the closest version match; newer versions may emit a compatibility warning.
- The original archive includes multiple alternative pickle models. The production inference path deliberately uses the JSON model used by the original `main.py`.

## Troubleshooting

**Model unavailable:** verify that `TIME4U_MODEL_DIR` points to the top-level `models` directory and that the JSON model, scaler pickle and feature-columns pickle are present.

**422 validation error:** check the exact category spelling and numeric bounds. Extra request fields are rejected.

**Frontend cannot connect:** confirm the backend is running on port 8000 and `VITE_API_URL` is correct. The configured frontend origin must appear in `TIME4U_CORS_ORIGINS`.

**Pickle/scikit-learn warning:** use the pinned backend requirements, especially scikit-learn 1.6.1. Do not replace the scaler or retrain the model without the original training pipeline and dataset.
