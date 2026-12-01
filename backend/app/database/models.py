from sqlalchemy import Column, Integer, Float, String, Boolean, DateTime, Index
from datetime import datetime, timezone
from app.database.db import Base

class Prediction(Base):
    __tablename__ = "predictions"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    Delivery_person_Age = Column(Integer, nullable=False)
    Delivery_person_Ratings = Column(Float, nullable=False)
    distance_km = Column(Float, nullable=False, index=True)
    order_hour = Column(Float, nullable=False)
    Weatherconditions = Column(String(32), nullable=False, index=True)
    Road_traffic_density = Column(String(16), nullable=False, index=True)
    Vehicle_condition = Column(Integer, nullable=False)
    Type_of_order = Column(String(24), nullable=False, index=True)
    Type_of_vehicle = Column(String(32), nullable=False, index=True)
    multiple_deliveries = Column(Integer, nullable=False)
    Festival = Column(Boolean, nullable=False)
    City = Column(String(24), nullable=False, index=True)
    predicted_minutes = Column(Float, nullable=False)
    estimated_arrival = Column(String(40), nullable=False)

Index("ix_predictions_timestamp_city", Prediction.timestamp, Prediction.City)
