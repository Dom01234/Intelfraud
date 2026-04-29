from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean
from datetime import datetime
from .database import Base

class ScamCase(Base):
    __tablename__ = "scam_cases"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(String, index=True)
    source = Column(String, default="Unknown")
    risk_score = Column(Float)
    label = Column(String)
    risk_level = Column(String)
    # Intelligence Details (Serialized JSON strings for flexibility)
    extracted_company = Column(String, nullable=True)
    company_legitimacy_score = Column(Float, default=0.0)
    financial_fraud_signal = Column(Boolean, default=False)
    
    # Advanced Transaction/Payment Details
    payment_risk_score = Column(Float, default=0.0)
    detected_upi_ids = Column(String, nullable=True) # Comma-separated or JSON
    detected_bank_accounts = Column(String, nullable=True)
    detected_crypto_addresses = Column(String, nullable=True)
    
    # Advanced URL Details
    link_safety_score = Column(Float, default=0.0)
    detected_urls = Column(String, nullable=True) # JSON list of analyzed URLs
    domain_age_days = Column(Integer, default=0)
    
    # NLP & Behavioral Details
    intent_label = Column(String, nullable=True)
    urgency_detected = Column(Boolean, default=False)
    psychological_pressure_score = Column(Float, default=0.0)
    
    # Output & Recommendations
    final_verdict = Column(String, default="Legitimate") # Legitimate, Suspicious, Scam
    recommendations = Column(String, nullable=True) # JSON list of suggestions
    
    timestamp = Column(DateTime, default=datetime.utcnow)

class Blacklist(Base):
    __tablename__ = "blacklist"
    
    id = Column(Integer, primary_key=True, index=True)
    entity_value = Column(String, unique=True, index=True) # Domain, Phone, or Company Name
    entity_type = Column(String) # 'domain', 'phone', 'company'
    reason = Column(String)
    added_on = Column(DateTime, default=datetime.utcnow)
