from sqlalchemy import Column, Integer, Float, String, ForeignKey
from database.database import Base
from sqlalchemy.orm import relationship

class NegotiationSession(Base):
    __tablename__ = "negotiation_sessions"

    id = Column(String, primary_key=True, index=True)
    hp = Column(Float)
    mp = Column(Float)
    lp = Column(Float)
    round = Column(Integer)
    status = Column(String, default="active") 

class NegotiationHistory(Base):
    __tablename__ = "negotiation_history"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, ForeignKey("negotiation_sessions.id"))
    round = Column(Integer)
    buyer_offer = Column(Float)
    bot_price = Column(Float)
    status = Column(String)