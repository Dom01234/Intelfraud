import joblib
import os
import re
import numpy as np
from typing import List, Dict

# Import new modules
from .modules.transaction_engine import transaction_engine
from .modules.url_engine import url_engine
from .modules.nlp_engine_v2 import nlp_engine_v2
from .modules.company_engine import company_engine

class MLEngine:
    def __init__(self, model_path="backend/ml_models/scam_detection_model.pkl"):
        self.model_path = model_path
        self.model = None
        self.load_model()
        
    def load_model(self):
        if os.path.exists(self.model_path):
            try:
                self.model = joblib.load(self.model_path)
                print("Core ML Model loaded successfully.")
            except Exception as e:
                print(f"Error loading model: {e}")
        else:
            print(f"Model file {self.model_path} not found. Running in rule-based mode.")

    def predict(self, text: str) -> Dict:
        try:
            # 1. Run Core ML Model Prediction (if available)
            ai_score = 0.5 # Default neutral
            if self.model:
                try:
                    prob = self.model.predict_proba([text])[0]
                    ai_score = prob[1] # Probability of 'Scam'
                except Exception:
                    pass

            # 2. Run Modular Intelligence Engines
            trans_res = transaction_engine.analyze(text)
            url_res = url_engine.analyze_urls(text)
            nlp_res = nlp_engine_v2.analyze_text(text)
            comp_res = company_engine.analyze_company(text)

            # 3. Calculate Core Scores (Normalized 0-100)
            company_legitimacy_score = comp_res["company_legitimacy_score"] * 100
            link_safety_score = url_res["link_safety_score"] * 100
            payment_risk_score = trans_res["payment_risk_score"] * 100
            
            # Calculate Final Scam Risk Score (Weighted average of all factors)
            base_risk = (ai_score * 0.3) + (trans_res["payment_risk_score"] * 0.3) + \
                        ((1 - url_res["link_safety_score"]) * 0.2) + \
                        ((1 - comp_res["company_legitimacy_score"]) * 0.1) + \
                        (nlp_res["psychological_pressure_score"] * 0.1)
            
            scam_risk_score = min(1.0, base_risk) * 100

            # 4. Determine Verdict & Label
            if scam_risk_score > 75:
                final_verdict = "Fake Job Scam"
                risk_level = "Critical"
                label = "Scam"
            elif scam_risk_score > 50:
                final_verdict = "Suspicious"
                risk_level = "High"
                label = "Scam"
            elif scam_risk_score > 25:
                final_verdict = "Caution"
                risk_level = "Medium"
                label = "Legit"
            else:
                final_verdict = "Legitimate Job"
                risk_level = "Low"
                label = "Legit"

            # 5. Generate Explanation (XAI)
            explanation = []
            if trans_res["findings"]: explanation.extend(trans_res["findings"])
            if url_res["findings"]: explanation.extend(url_res["findings"])
            if nlp_res["findings"]: explanation.extend(nlp_res["findings"])
            if comp_res["findings"]: explanation.extend(comp_res["findings"])
            
            if ai_score > 0.6:
                explanation.append(f"AI Model detected patterns matching {ai_score*100:.1f}% of known scams.")

            # 6. Generate Smart Recommendations
            recommendations = self.generate_recommendations(scam_risk_score, trans_res, url_res, comp_res)

            return {
                "scam_risk_score": round(scam_risk_score, 2),
                "company_legitimacy_score": round(company_legitimacy_score, 2),
                "link_safety_score": round(link_safety_score, 2),
                "payment_risk_score": round(payment_risk_score, 2),
                "final_verdict": final_verdict,
                "label": label,
                "risk_level": risk_level,
                "explanation": explanation,
                "recommendations": recommendations,
                "transaction_analysis": trans_res,
                "url_analysis": url_res,
                "company_analysis": comp_res,
                "nlp_intelligence": nlp_res
            }
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            print(f"Engine Error: {error_trace}")
            return {
                "error": f"Analysis Engine Error: {str(e)}",
                "trace": error_trace
            }

    def generate_recommendations(self, score, trans, urls, comp) -> List[str]:
        recs = []
        if score > 50:
            recs.append("⚠️ DO NOT proceed with any payment or share sensitive personal information.")
            recs.append("🛑 Report this message as a scam to the platform or authorities.")
        
        if trans["payment_risk_score"] > 0:
            recs.append("💡 Legitimate employers NEVER ask for money, security deposits, or 'laptop fees' during recruitment.")
            
        if urls["link_safety_score"] < 70:
            recs.append("🔗 Avoid clicking links in this message. Instead, visit the official company website manually.")
            
        if comp["company_legitimacy_score"] < 50:
            recs.append("🏢 Verify the company profile on LinkedIn and official business directories.")
            
        if not recs:
            recs.append("✅ This message appears legitimate, but always stay vigilant.")
            
        return recs

ml_engine = MLEngine()
