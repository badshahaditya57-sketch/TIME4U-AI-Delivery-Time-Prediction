from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.models import Prediction
from app.services.predictions import query_records

def analytics_rows(db: Session, **filters):
    return query_records(db, **filters).all()

def overview(db: Session, **filters):
    rows = analytics_rows(db, **filters)
    n = len(rows)
    vals = [r.predicted_minutes for r in rows]
    distances = [r.distance_km for r in rows]
    from collections import Counter
    traffic = Counter(r.Road_traffic_density for r in rows)
    today = __import__("datetime").datetime.now(__import__("datetime").timezone.utc).date()
    today_count = sum(1 for r in rows if (r.timestamp.date() if r.timestamp.tzinfo else r.timestamp.date()) == today)
    return {"total_predictions": n, "average_predicted_minutes": sum(vals)/n if n else 0,
        "median_predicted_minutes": sorted(vals)[n//2] if n and n%2 else ((sorted(vals)[n//2-1]+sorted(vals)[n//2])/2 if n else 0),
        "minimum_predicted_minutes": min(vals) if n else 0, "maximum_predicted_minutes": max(vals) if n else 0,
        "average_distance_km": sum(distances)/n if n else 0, "predictions_today": today_count,
        "most_common_traffic": traffic.most_common(1)[0][0] if traffic else None}

def distributions(db: Session, **filters):
    rows=analytics_rows(db, **filters)
    def count(attr):
        from collections import Counter
        return [{"name":k,"count":v} for k,v in sorted(Counter(getattr(r,attr) for r in rows).items())]
    return {"traffic":count("Road_traffic_density"),"weather":count("Weatherconditions"),
            "vehicle":count("Type_of_vehicle"),"city":count("City"),"order_type":count("Type_of_order"),
            "festival":[{"name":"Festival","count":sum(r.Festival for r in rows)},{"name":"No festival","count":sum(not r.Festival for r in rows)}]}

def trends(db: Session, **filters):
    rows=analytics_rows(db, **filters)
    from collections import defaultdict
    buckets=defaultdict(list)
    for r in rows:
        ts=r.timestamp
        key=ts.strftime("%Y-%m-%d")
        buckets[key].append(r.predicted_minutes)
    return [{"date":k,"count":len(v),"average_minutes":sum(v)/len(v)} for k,v in sorted(buckets.items())]

def breakdowns(db: Session, **filters):
    rows=analytics_rows(db, **filters)
    attrs=["Road_traffic_density","Weatherconditions","Type_of_vehicle","City","Type_of_order"]
    result={}
    for attr in attrs:
        from collections import defaultdict
        buckets=defaultdict(list)
        for r in rows: buckets[getattr(r,attr)].append(r.predicted_minutes)
        result[attr]=[{"name":k,"count":len(v),"average_minutes":sum(v)/len(v)} for k,v in sorted(buckets.items())]
    result["distance_scatter"]=[{"distance_km":r.distance_km,"predicted_minutes":r.predicted_minutes} for r in rows]
    result["hourly"]=[{"hour":h,"count":sum(1 for r in rows if int(r.order_hour)==h),"average_minutes":(sum(r.predicted_minutes for r in rows if int(r.order_hour)==h)/sum(1 for r in rows if int(r.order_hour)==h)) if any(int(r.order_hour)==h for r in rows) else 0} for h in range(24)]
    return result
