import re
try:
    import spacy
except ImportError:
    spacy = None

class CompanyEngine:
    def __init__(self):
        # Known companies database (Simulated)
        self.verified_companies = {
            "amazon": {"official_domain": "amazon.com", "is_verified": True},
            "google": {"official_domain": "google.com", "is_verified": True},
            "microsoft": {"official_domain": "microsoft.com", "is_verified": True},
            "infosys": {"official_domain": "infosys.com", "is_verified": True},
            "tcs": {"official_domain": "tcs.com", "is_verified": True},
            "wipro": {"official_domain": "wipro.com", "is_verified": True},
            "accenture": {"official_domain": "accenture.com", "is_verified": True}
        }
        self.blacklist_companies = ["direct-hiring-manager", "amazon-recruitment-team", "hr-dept-urgent"]
        
        # Load NLP model for NER
        if spacy:
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except Exception:
                self.nlp = None
        else:
            self.nlp = None
            
    def analyze_company(self, text):
        results = {
            "extracted_company": None,
            "company_legitimacy_score": 0.5, # Default to neutral
            "is_impersonation": False,
            "findings": []
        }
        
        # 1. Extract Company Name using SpaCy NER
        if self.nlp:
            doc = self.nlp(text)
            orgs = [ent.text for ent in doc.ents if ent.label_ == "ORG"]
            if orgs:
                results["extracted_company"] = orgs[0]
                results["findings"].append(f"Extracted company name: {orgs[0]}")
                
        # 2. Check Blacklist
        if results["extracted_company"]:
            company_lower = results["extracted_company"].lower()
            if any(bad in company_lower for bad in self.blacklist_companies):
                results["company_legitimacy_score"] -= 0.5
                results["is_impersonation"] = True
                results["findings"].append(f"Company '{results['extracted_company']}' is in the scam blacklist")
                
        # 3. Domain/Email mismatch (Check if text contains email)
        email_pattern = r'[\w\.-]+@([\w\.-]+)'
        emails = re.findall(email_pattern, text)
        if emails and results["extracted_company"]:
            company_key = results["extracted_company"].lower()
            found_official = False
            for key, data in self.verified_companies.items():
                if key in company_key:
                    found_official = True
                    # Check if email domain matches official domain
                    for email in emails:
                        if email == data["official_domain"]:
                            results["company_legitimacy_score"] = 1.0
                            results["findings"].append(f"Verified: Email matches official {results['extracted_company']} domain")
                        elif any(free in email for free in ['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com']):
                            results["company_legitimacy_score"] -= 0.4
                            results["findings"].append(f"High Risk: {results['extracted_company']} (official entity) does not use free email domains like {email}")
                        else:
                            results["company_legitimacy_score"] -= 0.3
                            results["findings"].append(f"Suspicious: Email domain '{email}' does not match official {results['extracted_company']} domain")
                    break
            if not found_official:
                 results["findings"].append(f"Company '{results['extracted_company']}' not in verified database. Proceed with caution.")

        # Ensure score stays within [0, 1]
        results["company_legitimacy_score"] = max(0.0, min(1.0, results["company_legitimacy_score"]))
        return results

company_engine = CompanyEngine()
