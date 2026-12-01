from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
from app.database.db import get_db
from app.schemas.prediction import PredictionInput
from app.services.predictions import create_prediction, serialize, query_records
from app.database.models import Prediction

router=APIRouter(tags=["predictions"])

@router.post("/predict")
def predict(data: PredictionInput, db: Session=Depends(get_db)):
    try:
        record=create_prediction(db,data.model_dump())
        return {"id":record.id,"prediction":record.predicted_minutes,"estimated_arrival":record.estimated_arrival,"timestamp":record.timestamp.isoformat(),"disclaimer":"Model estimate only; not a guaranteed delivery time."}
    except RuntimeError as exc: raise HTTPException(503,"Prediction model is unavailable") from exc
    except ValueError as exc: raise HTTPException(422,str(exc)) from exc
    except Exception as exc:
        db.rollback()
        raise HTTPException(500,"Prediction could not be completed") from exc

@router.get("/predictions")
def history(q:Optional[str]=None,city:Optional[str]=None,traffic:Optional[str]=None,weather:Optional[str]=None,vehicle:Optional[str]=None,order_type:Optional[str]=None,start:Optional[datetime]=None,end:Optional[datetime]=None,sort:str="newest",page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100),db:Session=Depends(get_db)):
    query=query_records(db,q=q,city=city,traffic=traffic,weather=weather,vehicle=vehicle,order_type=order_type,start=start,end=end,sort=sort)
    total=query.count()
    rows=query.offset((page-1)*page_size).limit(page_size).all()
    return {"items":[serialize(r) for r in rows],"total":total,"page":page,"page_size":page_size,"pages":(total+page_size-1)//page_size}

@router.get("/predictions/{prediction_id}")
def get_prediction(prediction_id:int,db:Session=Depends(get_db)):
    r=db.get(Prediction,prediction_id)
    if not r: raise HTTPException(404,"Prediction not found")
    return serialize(r)

@router.delete("/predictions/{prediction_id}")
def delete_prediction(prediction_id:int,db:Session=Depends(get_db)):
    r=db.get(Prediction,prediction_id)
    if not r: raise HTTPException(404,"Prediction not found")
    db.delete(r); db.commit()
    return {"deleted":1,"id":prediction_id}

@router.delete("/predictions")
def clear_predictions(db:Session=Depends(get_db)):
    count=db.query(Prediction).delete(synchronize_session=False); db.commit()
    return {"deleted":count}
