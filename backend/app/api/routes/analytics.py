from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
from app.database.db import get_db
from app.services.analytics import overview, distributions, trends, breakdowns

router=APIRouter(prefix="/analytics",tags=["analytics"])
def filters(city=None,traffic=None,weather=None,vehicle=None,order_type=None,start=None,end=None):
    return dict(city=city,traffic=traffic,weather=weather,vehicle=vehicle,order_type=order_type,start=start,end=end)

@router.get("/overview")
def get_overview(city:Optional[str]=None,traffic:Optional[str]=None,weather:Optional[str]=None,vehicle:Optional[str]=None,order_type:Optional[str]=None,start:Optional[datetime]=None,end:Optional[datetime]=None,db:Session=Depends(get_db)):
    return overview(db,**filters(city,traffic,weather,vehicle,order_type,start,end))
@router.get("/distribution")
def get_distribution(city:Optional[str]=None,traffic:Optional[str]=None,weather:Optional[str]=None,vehicle:Optional[str]=None,order_type:Optional[str]=None,start:Optional[datetime]=None,end:Optional[datetime]=None,db:Session=Depends(get_db)):
    return distributions(db,**filters(city,traffic,weather,vehicle,order_type,start,end))
@router.get("/trends")
def get_trends(city:Optional[str]=None,traffic:Optional[str]=None,weather:Optional[str]=None,vehicle:Optional[str]=None,order_type:Optional[str]=None,start:Optional[datetime]=None,end:Optional[datetime]=None,db:Session=Depends(get_db)):
    return trends(db,**filters(city,traffic,weather,vehicle,order_type,start,end))
@router.get("/breakdowns")
def get_breakdowns(city:Optional[str]=None,traffic:Optional[str]=None,weather:Optional[str]=None,vehicle:Optional[str]=None,order_type:Optional[str]=None,start:Optional[datetime]=None,end:Optional[datetime]=None,db:Session=Depends(get_db)):
    return breakdowns(db,**filters(city,traffic,weather,vehicle,order_type,start,end))
