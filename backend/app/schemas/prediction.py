from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Literal

Traffic = Literal["Low", "Medium", "High", "Jam"]
Weather = Literal["Fog", "Stormy", "Cloudy", "Sandstorms", "Windy", "Sunny"]
Order = Literal["Snack", "Meal", "Drinks", "Buffet"]
Vehicle = Literal["motorcycle", "scooter", "electric_scooter", "bicycle"]
City = Literal["Metropolitian", "Urban", "Semi-Urban"]

class PredictionInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    Delivery_person_Age: int = Field(gt=0, le=100)
    Delivery_person_Ratings: int = Field(gt=0, le=5)
    distance_km: float = Field(gt=0, lt=20, allow_inf_nan=False)
    order_hour: float = Field(ge=0, le=23, allow_inf_nan=False)
    Weatherconditions: Weather
    Road_traffic_density: Traffic
    Vehicle_condition: int = Field(ge=0, le=3)
    Type_of_order: Order
    Type_of_vehicle: Vehicle
    multiple_deliveries: int = Field(ge=0, le=3)
    Festival: bool
    City: City

    @field_validator("Delivery_person_Ratings")
    @classmethod
    def rating_finite(cls, v):
        if not 0 < v <= 5: raise ValueError("Rating must be greater than 0 and at most 5")
        return v

class PredictionResult(BaseModel):
    id: int
    prediction: float
    estimated_arrival: str
    timestamp: str
    disclaimer: str = "Model estimate only; not a guaranteed delivery time."

class HealthResponse(BaseModel):
    status: str
    version: str
