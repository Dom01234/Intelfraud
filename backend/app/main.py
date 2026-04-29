from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from . import models, schemas, database
from .ml_engine import ml_engine

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Job Scam Detection API", version="1.0")

# Dependency
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"message": "Job Scam Detection API is running"}

@app.post("/predict", response_model=schemas.JobResponse)
def predict_scam(request: schemas.JobRequest, db: Session = Depends(get_db)):
    # Get prediction from upgraded engine
    result = ml_engine.predict(request.text)
    
    if "error" in result:
        # If the engine returned an error, we still want to log the attempt but with limited data
        db_case = models.ScamCase(
            text=request.text,
            source=request.source,
            risk_score=0.0,
            label="Error",
            risk_level="Unknown",
            final_verdict="System Error",
            recommendations=json.dumps([f"System Error: {result['error']}"])
        )
        db.add(db_case)
        db.commit()
        error_detail = result.get("trace", result["error"])
        print(f"Raising HTTPException: {error_detail}")
        raise HTTPException(status_code=500, detail=error_detail)

    # Save to database with new fields
    comp_data = result.get("company_analysis") or {}
    trans_data = result.get("transaction_analysis") or {}
    url_data = result.get("url_analysis") or {}
    nlp_data = result.get("nlp_intelligence") or {}
    
    detected_urls_list = url_data.get("detected_urls") or []
    domain_age = 0
    if detected_urls_list and len(detected_urls_list) > 0:
        first_url = detected_urls_list[0]
        domain_age = first_url.get("whois", {}).get("age_days", 0)

    import json
    db_case = models.ScamCase(
        text=request.text,
        source=request.source,
        risk_score=result.get("scam_risk_score", 0.0),
        label=result.get("label", "Unknown"),
        risk_level=result.get("risk_level", "Unknown"),
        
        extracted_company=comp_data.get("extracted_company"),
        company_legitimacy_score=result.get("company_legitimacy_score", 0.0),
        financial_fraud_signal=result.get("payment_risk_score", 0.0) > 0,
        
        payment_risk_score=result.get("payment_risk_score", 0.0),
        detected_upi_ids=",".join(trans_data.get("detected_upi", [])),
        detected_bank_accounts=",".join(trans_data.get("detected_bank_accounts", [])),
        detected_crypto_addresses=",".join([f"{c}:{a}" for c, a in trans_data.get("detected_crypto", [])]),
        
        link_safety_score=result.get("link_safety_score", 100.0),
        detected_urls=json.dumps(detected_urls_list),
        domain_age_days=domain_age,
        
        intent_label=nlp_data.get("intent_label"),
        urgency_detected=nlp_data.get("urgency_detected", False),
        psychological_pressure_score=nlp_data.get("psychological_pressure_score", 0.0),
        
        final_verdict=result.get("final_verdict", "Unknown"),
        recommendations=json.dumps(result.get("recommendations", []))
    )
    db.add(db_case)
    db.commit()
    db.refresh(db_case)
    
    return result

@app.get("/history", response_model=List[schemas.CaseRecord])
def get_history(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    cases = db.query(models.ScamCase).order_by(models.ScamCase.timestamp.desc()).offset(skip).limit(limit).all()
    return cases
