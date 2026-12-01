# ML artifact compatibility notes

The original `main.py` loads `models/xgb_model.json`, `models/standard_scaler.pkl`, and `models/feature_columns.pkl`.

Inspection of the serialized feature list and loaded objects established that all three use 21 features in the same order. The feature list starts with the numeric rider/route fields and continues with one-hot columns for order, vehicle, festival, city, and weather. The saved list includes `Festival_Yes`, not `Festival_True`.

The refactored service preserves the JSON XGBoost model and fitted scaler and maps the Boolean Festival input directly to the persisted `Festival_Yes` column. Other categories use pandas one-hot encoding with `drop_first=True`, then reindex to the exact serialized feature list. The service verifies dimensions and model feature names at load time.

The original pickle alternatives were retained but are not loaded by the active path. No training, model replacement, accuracy claim, or invented evaluation was performed.
