import os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ["TIME4U_DATABASE_URL"]="sqlite:////tmp/time4u_pytest.db"
from fastapi.testclient import TestClient
from app.main import app
from app.ml.predictor import model_service
import pytest

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c: yield c

def valid():
    return {"Delivery_person_Age":28,"Delivery_person_Ratings":4,"distance_km":5.0,"order_hour":19.0,
    "Weatherconditions":"Sunny","Road_traffic_density":"Medium","Vehicle_condition":2,"Type_of_order":"Meal",
    "Type_of_vehicle":"motorcycle","multiple_deliveries":1,"Festival":False,"City":"Metropolitian"}

def test_health(client):
    assert client.get("/health").status_code==200
    assert client.get("/health/model").json()["available"] is True

def test_real_prediction(client):
    r=client.post("/predict",json=valid()); assert r.status_code==200, r.text
    assert 0 < r.json()["prediction"] < 200
    assert r.json()["id"] > 0

@pytest.mark.parametrize("field,value",[
    ("Delivery_person_Age",0),("Delivery_person_Ratings",6),("distance_km",20),
    ("order_hour",24),("Road_traffic_density","jam"),("Weatherconditions","Rain"),
    ("Type_of_vehicle","car"),("City","Patna"),("Delivery_person_Age",None)])
def test_invalid_inputs(client,field,value):
    p=valid(); p[field]=value
    assert client.post("/predict",json=p).status_code==422

def test_history_analytics_and_exports(client):
    assert client.get("/predictions").json()["total"]>=1
    assert client.get("/analytics/overview").json()["total_predictions"]>=1
    assert "text/csv" in client.get("/export/csv").headers["content-type"]
    # retrieve a real id from history and export its PDF
    pid=client.get("/predictions").json()["items"][0]["id"]
    assert "application/pdf" in client.get(f"/export/pdf/{pid}").headers["content-type"]
    assert client.delete(f"/predictions/{pid}").status_code==200

def test_feature_schema_and_transform():
    from app.ml.predictor import model_service
    assert model_service.ready
    assert len(model_service.feature_columns)==21
    transformed=model_service.transform(valid())
    assert transformed.shape==(1,21)

def test_root_and_detail(client):
    assert client.get("/").json()["name"]=="TIME4U"
    created=client.post("/predict",json=valid()).json()
    assert client.get(f"/predictions/{created['id']}").json()["id"]==created["id"]

def test_filter_and_single_csv(client):
    client.post("/predict",json=valid())
    filtered=client.get("/predictions",params={"city":"Metropolitian","traffic":"Medium"})
    assert filtered.status_code==200 and filtered.json()["total"]>=1
    pid=filtered.json()["items"][0]["id"]
    assert "text/csv" in client.get(f"/export/csv/{pid}").headers["content-type"]

def test_clear_history(client):
    assert client.delete("/predictions").json()["deleted"]>=0
    assert client.get("/predictions").json()["total"]==0

def test_one_hot_values_follow_saved_training_schema():
    from app.ml.predictor import model_service
    p=valid()
    encoded=model_service.encode(p)
    assert encoded.loc[0,"Type_of_order_Meal"]==1
    assert encoded.loc[0,"Type_of_vehicle_motorcycle"]==1
    assert encoded.loc[0,"Weatherconditions_Sunny"]==1
    assert encoded.loc[0,"Festival_Yes"]==0
    assert encoded.loc[0,"City_Semi-Urban"]==0
    assert encoded.loc[0,"City_Urban"]==0
    assert encoded.loc[0,"Weatherconditions_Fog"]==0
    p["Festival"]=True
    p["City"]="Urban"
    p["Type_of_vehicle"]="bicycle"
    encoded=model_service.encode(p)
    assert encoded.loc[0,"Festival_Yes"]==1
    assert encoded.loc[0,"City_Urban"]==1
    assert encoded.loc[0,"Type_of_vehicle_motorcycle"]==0

def test_missing_required_field(client):
    p=valid(); p.pop("Weatherconditions")
    assert client.post("/predict",json=p).status_code==422
