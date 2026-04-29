import re
try:
    import nltk
    from nltk.tokenize import word_tokenize
    from nltk.sentiment import SentimentIntensityAnalyzer
except ImportError:
    nltk = None

class NLPEngineV2:
    def __init__(self):
        self.urgency_keywords = [
            'urgent', 'immediately', 'now', 'today', 'limited', 'last chance', 'asap',
            'within 24 hours', 'expires', 'hurry', 'quickly'
        ]
        self.pressure_keywords = [
            'must', 'required', 'mandatory', 'pay', 'deposit', 'fee', 'charge',
            'registration', 'verification', 'laptop deposit', 'security deposit'
        ]
        self.fake_promise_keywords = [
            'no interview', 'direct join', 'high salary', 'work from home',
            'no experience', 'weekly credit', 'guaranteed'
        ]
        
        # Download NLTK data if needed
        if nltk:
            try:
                nltk.download('vader_lexicon', quiet=True)
                nltk.download('punkt', quiet=True)
                self.sia = SentimentIntensityAnalyzer()
            except Exception:
                self.sia = None
        else:
            self.sia = None
            
    def analyze_text(self, text):
        text_lower = text.lower()
        results = {
            "intent_label": "Unknown",
            "urgency_detected": False,
            "psychological_pressure_score": 0.0,
            "findings": [],
            "sentiment": None
        }
        
        # 1. Urgency Detection
        urgency_matches = [kw for kw in self.urgency_keywords if re.search(r'\b' + re.escape(kw) + r'\b', text_lower)]
        if urgency_matches:
            results["urgency_detected"] = True
            results["findings"].append(f"Detected urgency manipulation: {', '.join(urgency_matches)}")
            results["psychological_pressure_score"] += 0.3
            
        # 2. Pressure & Demands Detection
        pressure_matches = [kw for kw in self.pressure_keywords if re.search(r'\b' + re.escape(kw) + r'\b', text_lower)]
        if pressure_matches:
            results["findings"].append(f"Detected psychological pressure/demands: {', '.join(pressure_matches)}")
            results["psychological_pressure_score"] += 0.4
            
        # 3. Fake Promises Detection
        promise_matches = [kw for kw in self.fake_promise_keywords if re.search(r'\b' + re.escape(kw) + r'\b', text_lower)]
        if promise_matches:
            results["findings"].append(f"Detected potential fake promises: {', '.join(promise_matches)}")
            results["psychological_pressure_score"] += 0.3
            
        # 4. Sentiment Analysis (using VADER)
        if self.sia:
            scores = self.sia.polarity_scores(text)
            results["sentiment"] = scores
            if scores['compound'] < -0.3:
                results["findings"].append("Negative/Aggressive sentiment detected")
                results["psychological_pressure_score"] += 0.1
                
        # 5. Intent Classification (Simple Rule-based)
        if results["urgency_detected"] and any(kw in text_lower for kw in ['pay', 'fee', 'deposit']):
            results["intent_label"] = "Urgent Payment Request (High Risk)"
        elif any(kw in text_lower for kw in ['interview', 'meeting', 'technical']):
            results["intent_label"] = "Recruitment Coordination"
        elif any(kw in text_lower for kw in ['whatsapp', 'telegram', 'join link']):
            results["intent_label"] = "Redirection to Private Platform (Medium Risk)"
        else:
            results["intent_label"] = "General Job Information"
            
        # Cap pressure score
        results["psychological_pressure_score"] = min(results["psychological_pressure_score"], 1.0)
        
        return results

nlp_engine_v2 = NLPEngineV2()
