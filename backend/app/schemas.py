from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class JobRequest(BaseModel):
    text: str
    source: Optional[str] = "Web"

class JobResponse(BaseModel):
    # Core Scores
    scam_risk_score: float
    company_legitimacy_score: float
    link_safety_score: float
    payment_risk_score: float
    
    # Verdicts
    final_verdict: str # Legitimate, Suspicious, Scam
    label: str # Scam, Legit
    risk_level: str # Low, Medium, High, Critical
    
    # Detailed Analysis
    explanation: List[str]
    recommendations: List[str]
    
    # Module Breakdowns (Nested structure for UI flexibility)
    transaction_analysis: Optional[dict] = None
    url_analysis: Optional[dict] = None
    company_analysis: Optional[dict] = None
    nlp_intelligence: Optional[dict] = None

class CaseRecord(BaseModel):
    id: int
    text: str
    source: str
    risk_score: float # Keeping original score name for backward compatibility if needed
    label: str
    risk_level: str
    timestamp: datetime
    
    # Advanced fields
    extracted_company: Optional[str]
    company_legitimacy_score: Optional[float]
    financial_fraud_signal: Optional[bool]
    
    payment_risk_score: Optional[float]
    detected_upi_ids: Optional[str]
    detected_bank_accounts: Optional[str]
    detected_crypto_addresses: Optional[str]
    
    link_safety_score: Optional[float]
    detected_urls: Optional[str]
    domain_age_days: Optional[int]
    
    intent_label: Optional[str]
    urgency_detected: Optional[bool]
    psychological_pressure_score: Optional[float]
    
    final_verdict: Optional[str]
    recommendations: Optional[str]

    class Config:
        from_attributes = True
