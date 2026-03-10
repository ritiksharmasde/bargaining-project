from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from flask import session
from pydantic import BaseModel
from sqlalchemy.orm import Session
import uuid
from fastapi.middleware.cors import CORSMiddleware

from services.negotiation_engine import NegotiationEngine
from database.database import SessionLocal, engine
from database.models import NegotiationSession, NegotiationHistory
from database.database import Base

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class StartNegotiationRequest(BaseModel):
    hp: float
    mp: float
    lp: float


class OfferRequest(BaseModel):
    session_id: str
    buyer_offer: float


@app.post("/start")
def start_negotiation(data: StartNegotiationRequest, db: Session = Depends(get_db)):
    session_id = str(uuid.uuid4())

    new_session = NegotiationSession(
        id=session_id,
        hp=data.hp,
        mp=data.mp,
        lp=data.lp,
        round=1
    )
    db.add(new_session)
    db.commit()

    return {
        "message": "Negotiation started",
        "session_id": session_id,
        "hp": data.hp 
    }
    


@app.post("/offer")
def make_offer(data: OfferRequest, db: Session = Depends(get_db)):

    session = db.query(NegotiationSession).filter(
        NegotiationSession.id == data.session_id
    ).first()
    if not session:
        return {"error": "Invalid session"}

# 🚀 NEW CHECK
    if session.status != "active":
        return {
            "error": "Negotiation already completed",
            "final_status": session.status
        }

    if not session:
        return {"error": "Invalid session"}

    if session.round > 3:
        session.status = "rejected"
        db.commit()
        return {
            "status": "reject",
            "message": "Maximum negotiation rounds reached"
        }
    engine = NegotiationEngine(
        session.hp,
        session.mp,
        session.lp
    )
    result = engine.calculate_counter(
        data.buyer_offer,
        session.round
    )
    # Save history
    history_entry = NegotiationHistory(
        session_id=session.id,
        round=session.round,
        buyer_offer=data.buyer_offer,
        bot_price=result["price"],
        status=result["status"]
    )
    db.add(history_entry)
    db.commit()


    if result["status"] == "counter":
        session.round += 1
        db.commit()

    elif result["status"] == "accept":
        session.status = "accepted"
        db.commit()

    else:
        session.status = "rejected"
        db.commit()

    return result
@app.get("/analytics")
def get_analytics(db: Session = Depends(get_db)):

    sessions = db.query(NegotiationSession).all()

    total_sessions = len(sessions)

    completed_sessions = [s for s in sessions if s.status != "active"]
    accepted_sessions = [s for s in sessions if s.status == "accepted"]
    rejected_sessions = [s for s in sessions if s.status == "rejected"]

    total_completed = len(completed_sessions)
    total_accepted = len(accepted_sessions)
    total_rejected = len(rejected_sessions)

    # Success Rate
    if total_completed == 0:
        success_rate = 0
    else:
        success_rate = (total_accepted / total_completed) * 100

    # Calculate advanced metrics
    total_discount = 0
    total_margin_retained = 0
    total_revenue_uplift = 0

    for session in accepted_sessions:

        # Get final price from last history entry
        last_entry = db.query(NegotiationHistory)\
            .filter(NegotiationHistory.session_id == session.id)\
            .order_by(NegotiationHistory.round.desc())\
            .first()

        if not last_entry:
            continue

        final_price = last_entry.bot_price

        # Average Discount %
        discount = ((session.hp - final_price) / session.hp) * 100
        total_discount += discount

        # Margin Retained %
        if (session.hp - session.lp) != 0:
            margin_retained = ((final_price - session.lp) / (session.hp - session.lp)) * 100
            total_margin_retained += margin_retained

        # Revenue Uplift %
        uplift = ((final_price - session.lp) / session.lp) * 100
        total_revenue_uplift += uplift

    if total_accepted == 0:
        avg_discount = 0
        avg_margin_retained = 0
        avg_uplift = 0
    else:
        avg_discount = total_discount / total_accepted
        avg_margin_retained = total_margin_retained / total_accepted
        avg_uplift = total_revenue_uplift / total_accepted

    # Drop-off Rate
    if total_sessions == 0:
        drop_off_rate = 0
    else:
        drop_off_rate = (total_rejected / total_sessions) * 100

    return {
        "total_sessions": total_sessions,
        "completed_negotiations": total_completed,
        "accepted_deals": total_accepted,
        "rejected_deals": total_rejected,
        "success_rate_percent": round(success_rate, 2),
        "average_discount_percent": round(avg_discount, 2),
        "average_margin_retained_percent": round(avg_margin_retained, 2),
        "revenue_uplift_percent": round(avg_uplift, 2),
        "drop_off_rate_percent": round(drop_off_rate, 2)
    }