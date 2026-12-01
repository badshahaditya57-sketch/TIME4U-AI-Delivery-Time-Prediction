from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.config import FRONTEND_ORIGINS, APP_VERSION
from app.database.db import Base, engine
from app.database import models
from app.ml.predictor import model_service
from app.api.routes import predictions, analytics, exports

logging.basicConfig(level=logging.INFO)
logger=logging.getLogger("time4u")

@asynccontextmanager
async def lifespan(app:FastAPI):
    Base.metadata.create_all(bind=engine)
    try:
        model_service.load()
        logger.info("TIME4U model artifacts loaded successfully")
    except Exception:
        logger.exception("TIME4U model failed to load")
    yield

app=FastAPI(title="TIME4U API",description="AI delivery time prediction and prediction intelligence",version=APP_VERSION,lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=FRONTEND_ORIGINS,allow_credentials=True,allow_methods=["GET","POST","DELETE"],allow_headers=["Content-Type","Authorization"])
app.include_router(predictions.router)
app.include_router(analytics.router)
app.include_router(exports.router)

@app.get("/")
def root(): return {"name":"TIME4U","message":"AI Delivery Time Prediction and Intelligence Platform","status":"online","version":APP_VERSION}
@app.get("/health")
def health(): return {"status":"healthy","version":APP_VERSION}
@app.get("/health/model")
def model_health():
    return JSONResponse(status_code=200 if model_service.ready else 503,content={"available":model_service.ready,"algorithm":"XGBoost Regressor","features":len(model_service.feature_columns) if model_service.ready else None,"artifact_status":"loaded" if model_service.ready else "unavailable"})

@app.get("/model/importance")
def model_importance():
    if not model_service.ready:
        return JSONResponse(status_code=503, content={"available": False})
    try:
        values = model_service.model.feature_importances_
        items = [{"feature": name, "importance": float(value)} for name, value in zip(model_service.feature_columns, values)]
        items.sort(key=lambda item: item["importance"], reverse=True)
        return {"available": True, "method": "XGBoost native gain importance via feature_importances_ (default tree importance type)", "items": items}
    except Exception:
        return JSONResponse(status_code=501, content={"available": False})
