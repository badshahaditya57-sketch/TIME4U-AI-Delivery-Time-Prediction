from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from io import StringIO, BytesIO
from datetime import datetime
import csv
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from app.database.db import get_db
from app.database.models import Prediction
from app.services.predictions import serialize, query_records

router=APIRouter(prefix="/export",tags=["exports"])
FIELDS=["id","timestamp","distance_km","City","Road_traffic_density","Weatherconditions","Type_of_vehicle","Type_of_order","predicted_minutes","estimated_arrival","Delivery_person_Age","Delivery_person_Ratings","Vehicle_condition","order_hour","multiple_deliveries","Festival"]

@router.get("/csv")
def export_csv(q:str|None=None,city:str|None=None,traffic:str|None=None,weather:str|None=None,vehicle:str|None=None,order_type:str|None=None,start:datetime|None=None,end:datetime|None=None,db:Session=Depends(get_db)):
    rows=query_records(db,q=q,city=city,traffic=traffic,weather=weather,vehicle=vehicle,order_type=order_type,start=start,end=end).all()
    out=StringIO(); writer=csv.DictWriter(out,fieldnames=FIELDS); writer.writeheader()
    for r in rows:
        data=serialize(r); writer.writerow({k:data.get(k) for k in FIELDS})
    out.seek(0)
    return StreamingResponse(iter([out.getvalue()]),media_type="text/csv",headers={"Content-Disposition":"attachment; filename=time4u-predictions.csv"})

@router.get("/pdf/{prediction_id}")
def export_pdf(prediction_id:int,db:Session=Depends(get_db)):
    r=db.get(Prediction,prediction_id)
    if not r: raise HTTPException(404,"Prediction not found")
    d=serialize(r); buf=BytesIO(); doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=48,leftMargin=48,topMargin=48,bottomMargin=48)
    styles=getSampleStyleSheet(); story=[Paragraph("TIME4U — Delivery prediction report",styles["Title"]),Spacer(1,12),Paragraph(f"Prediction #{r.id}",styles["Heading2"]),Spacer(1,8)]
    data=[["Field","Value"],["Created",d["timestamp"]],["Predicted delivery time",f'{r.predicted_minutes:.1f} minutes'],["Estimated arrival",r.estimated_arrival],["Distance",f"{r.distance_km:.1f} km"],["City",r.City],["Traffic",r.Road_traffic_density],["Weather",r.Weatherconditions],["Vehicle",r.Type_of_vehicle],["Order type",r.Type_of_order],["Rider age / rating",f"{r.Delivery_person_Age} / {r.Delivery_person_Ratings}"],["Vehicle condition",str(r.Vehicle_condition)],["Multiple deliveries",str(r.multiple_deliveries)],["Festival",str(r.Festival)]]
    table=Table(data,colWidths=[175,300]); table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#17243C")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.4,colors.HexColor("#D7DEEA")),("PADDING",(0,0),(-1,-1),8),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F3F5FA")])]))
    story += [table,Spacer(1,18),Paragraph("Model: original supplied XGBoost Regressor. This is a model estimate, not a guaranteed delivery time. Analytics describe saved predictions and do not represent actual delivery outcomes.",styles["BodyText"])]
    doc.build(story); buf.seek(0)
    return StreamingResponse(buf,media_type="application/pdf",headers={"Content-Disposition":f"attachment; filename=time4u-prediction-{prediction_id}.pdf"})

@router.get("/csv/{prediction_id}")
def export_one_csv(prediction_id:int,db:Session=Depends(get_db)):
    r=db.get(Prediction,prediction_id)
    if not r: raise HTTPException(404,"Prediction not found")
    out=StringIO(); writer=csv.DictWriter(out,fieldnames=FIELDS); writer.writeheader()
    data=serialize(r); writer.writerow({k:data.get(k) for k in FIELDS}); out.seek(0)
    return StreamingResponse(iter([out.getvalue()]),media_type="text/csv",headers={"Content-Disposition":f"attachment; filename=time4u-prediction-{prediction_id}.csv"})
