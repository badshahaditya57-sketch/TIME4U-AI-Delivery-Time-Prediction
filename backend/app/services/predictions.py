from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.database.models import Prediction
from app.ml.predictor import model_service

def arrival_for(order_hour: float, minutes: float) -> str:
    start = datetime(2000, 1, 1, int(order_hour), int(round((order_hour % 1) * 60)))
    arrival = start + timedelta(minutes=minutes)
    day = "next day" if arrival.date() > start.date() else "same day"
    return f"{arrival.strftime('%I:%M %p').lstrip('0')} ({day})"

def create_prediction(db: Session, data: dict):
    predicted = model_service.predict(data)
    arrival = arrival_for(data["order_hour"], predicted)
    record = Prediction(**data, predicted_minutes=predicted, estimated_arrival=arrival)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

def serialize(record: Prediction):
    ts = record.timestamp
    if ts.tzinfo is None: ts = ts.replace(tzinfo=timezone.utc)
    return {
        "id": record.id, "timestamp": ts.isoformat(), "Delivery_person_Age": record.Delivery_person_Age,
        "Delivery_person_Ratings": record.Delivery_person_Ratings, "distance_km": record.distance_km,
        "order_hour": record.order_hour, "Weatherconditions": record.Weatherconditions,
        "Road_traffic_density": record.Road_traffic_density, "Vehicle_condition": record.Vehicle_condition,
        "Type_of_order": record.Type_of_order, "Type_of_vehicle": record.Type_of_vehicle,
        "multiple_deliveries": record.multiple_deliveries, "Festival": record.Festival,
        "City": record.City, "predicted_minutes": record.predicted_minutes,
        "estimated_arrival": record.estimated_arrival
    }

def query_records(db: Session, *, q=None, city=None, traffic=None, weather=None, vehicle=None, order_type=None, start=None, end=None, sort="newest"):
    query = db.query(Prediction)
    if q:
        if q.isdigit(): query = query.filter(Prediction.id == int(q))
        else: query = query.filter(Prediction.City.ilike(f"%{q}%"))
    for col, value in [(Prediction.City,city),(Prediction.Road_traffic_density,traffic),(Prediction.Weatherconditions,weather),(Prediction.Type_of_vehicle,vehicle),(Prediction.Type_of_order,order_type)]:
        if value: query = query.filter(col == value)
    if start: query = query.filter(Prediction.timestamp >= start)
    if end: query = query.filter(Prediction.timestamp <= end)
    return query.order_by(Prediction.predicted_minutes.asc() if sort == "fastest" else Prediction.predicted_minutes.desc() if sort == "slowest" else desc(Prediction.timestamp))
