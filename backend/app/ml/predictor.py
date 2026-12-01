import joblib
import numpy as np
import pandas as pd
import xgboost as xgb
from pathlib import Path
from app.core.config import MODEL_DIR

TRAFFIC_MAP = {"Low": 0, "Medium": 1, "High": 2, "Jam": 3}
CATEGORICAL = ["Type_of_order", "Type_of_vehicle", "City", "Weatherconditions"]

class ModelService:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_columns = None
        self.error = None

    def load(self):
        try:
            model_path = MODEL_DIR / "xgb_model.json"
            scaler_path = MODEL_DIR / "standard_scaler.pkl"
            columns_path = MODEL_DIR / "feature_columns.pkl"
            for p in (model_path, scaler_path, columns_path):
                if not p.is_file(): raise FileNotFoundError(f"Required model artifact missing: {p.name}")
            model = xgb.XGBRegressor()
            model.load_model(str(model_path))
            scaler = joblib.load(scaler_path)
            columns = joblib.load(columns_path)
            if len(columns) != 21 or getattr(scaler, "n_features_in_", None) != len(columns) or getattr(model, "n_features_in_", None) != len(columns):
                raise ValueError("Model, scaler, and saved feature schema dimensions do not agree")
            model_names = model.get_booster().feature_names
            if model_names and list(model_names) != list(columns):
                raise ValueError("Model feature order differs from feature_columns.pkl")
            self.model, self.scaler, self.feature_columns = model, scaler, list(columns)
            self.error = None
        except Exception as exc:
            self.model = self.scaler = self.feature_columns = None
            self.error = f"{type(exc).__name__}: {exc}"
            raise

    @property
    def ready(self):
        return self.model is not None and self.scaler is not None and self.feature_columns is not None

    def encode(self, payload: dict) -> pd.DataFrame:
        if not self.ready:
            raise RuntimeError("Prediction model is not available")
        encoded = {
            "Delivery_person_Age": payload["Delivery_person_Age"],
            "Delivery_person_Ratings": payload["Delivery_person_Ratings"],
            "distance_km": payload["distance_km"],
            "order_hour": payload["order_hour"],
            "Road_traffic_density": TRAFFIC_MAP[payload["Road_traffic_density"]],
            "Vehicle_condition": payload["Vehicle_condition"],
            "multiple_deliveries": payload["multiple_deliveries"],
            "Festival_Yes": int(payload["Festival"]),
        }
        # Expand categorical values against the persisted training columns.
        # This avoids pandas inferring a one-row category set and dropping its
        # only category when drop_first=True is applied to a single prediction.
        prefixes = {
            "Type_of_order_": "Type_of_order",
            "Type_of_vehicle_": "Type_of_vehicle",
            "City_": "City",
            "Weatherconditions_": "Weatherconditions",
        }
        for feature in self.feature_columns:
            for prefix, source_field in prefixes.items():
                if feature.startswith(prefix):
                    category = feature[len(prefix):]
                    encoded[feature] = int(payload[source_field] == category)
                    break
        X = pd.DataFrame([[encoded.get(column, 0) for column in self.feature_columns]],
                         columns=self.feature_columns)
        if list(X.columns) != self.feature_columns or X.shape[1] != self.scaler.n_features_in_:
            raise ValueError("Transformed feature schema does not match the training schema")
        return X

    def transform(self, payload: dict):
        return self.scaler.transform(self.encode(payload))

    def predict(self, payload: dict) -> float:
        values = np.asarray(self.model.predict(self.transform(payload))).reshape(-1)
        if values.size != 1 or not np.isfinite(values[0]) or values[0] <= 0:
            raise ValueError("The model produced an invalid delivery-time estimate")
        return float(values[0])

model_service = ModelService()
