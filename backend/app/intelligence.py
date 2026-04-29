try:
    import spacy
except Exception:
    spacy = None
try:
    import whois
except Exception:
    whois = None
import datetime
import re
from urllib.parse import urlparse

# Load NLP model
if spacy:
    try:
        nlp = spacy.load("en_core_web_sm")
    except Exception:
        nlp = None
else:
    nlp = None

class IntelligenceEngine:
    def __init__(self):
        # Knowledge Base of Known Companies (Simulated for Demo)
        self.known_companies = {
            "amazon": {"domain": "amazon.com", "founded": "1994", "industry": "E-commerce"},
            "google": {"domain": "google.com", "founded": "1998", "industry": "Technology"},
            "microsoft": {"domain": "microsoft.com", "founded": "1975", "industry": "Technology"},
            "infosys": {"domain": "infosys.com", "founded": "1981", "industry": "IT Services"},
            "tcs": {"domain": "tcs.com", "founded": "1968", "industry": "IT Services"},
            "wipro": {"domain": "wipro.com", "founded": "1945", "industry": "IT Services"},
            "accenture": {"domain": "accenture.com", "founded": "1989", "industry": "IT Services"},
            "deloitte": {"domain": "deloitte.com", "founded": "1845", "industry": "Consulting"}
        }
        
        # Blacklist of Known Scam Domains/Companies (Simulated)
        self.blacklist = [
            "career-amazon-hiring.com", "infosys-recruitment-team.net", "google-jobs-offers.org",
            "direct-hiring-manager", "hr-dept-urgent"
        ]

    def extract_company(self, text):
        if not nlp:
            return "Unknown (NLP Error)"
            
        doc = nlp(text)
        companies = [ent.text for ent in doc.ents if ent.label_ == "ORG"]
        
        # Heuristic: Pick the most frequent ORG or first one
        if companies:
            return companies[0]
        return None
    
    def extract_profile(self, text):
        company = self.extract_company(text)
        doc = nlp(text) if nlp else None
        emails = re.findall(r'[\\w\\.-]+@[\\w\\.-]+', text)
        phone_matches = re.findall(r'(?:\\+\\d{1,3}[\\s-]?)?(?:\\d{10}|\\d{3}[\\s-]\\d{3}[\\s-]\\d{4})', text)
        urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text)
        website = urls[0] if urls else None
        https_status = None
        if website:
            https_status = "HTTPS" if website.lower().startswith("https://") else "HTTP"
        gpes = []
        roles = []
        if doc:
            gpes = [ent.text for ent in doc.ents if ent.label_ == "GPE"]
            roles = [ent.text for ent in doc.ents if ent.label_ in ("PERSON", "NORP")]
        text_lower = text.lower()
        dept = None
        for d in ["hr", "human resources", "sales", "marketing", "engineering", "it", "finance", "operations"]:
            if re.search(r"\\b" + re.escape(d) + r"\\b", text_lower):
                dept = d
                break
        role = None
        for r in ["developer", "engineer", "analyst", "manager", "intern", "consultant", "designer"]:
            if re.search(r"\\b" + re.escape(r) + r"\\b", text_lower):
                role = r
                break
        industry = None
        if company:
            key = company.lower()
            for k, v in self.known_companies.items():
                if k in key:
                    industry = v.get("industry")
                    break
        return {
            "company_name": company,
            "industry": industry,
            "headquarters": gpes[0] if gpes else None,
            "role": role,
            "department": dept,
            "contact_email": emails[0] if emails else None,
            "contact_phone": phone_matches[0] if phone_matches else None,
            "website": website,
            "https_status": https_status
        }

    def analyze_domain(self, domain):
        try:
            if not whois:
                return {"age_days": 0, "status": "Unknown", "details": "Whois module not available"}
            w = whois.whois(domain)
            
            creation_date = w.creation_date
            if isinstance(creation_date, list):
                creation_date = creation_date[0]
                
            if not creation_date:
                return {"age_days": 0, "status": "Unknown", "details": "Whois data hidden"}
            
            now = datetime.datetime.now()
            age = (now - creation_date).days
            
            return {
                "age_days": age,
                "creation_date": creation_date.strftime("%Y-%m-%d"),
                "status": "Legit" if age > 365 else "Suspicious (New Domain)"
            }
        except Exception as e:
            return {"age_days": 0, "status": "Error", "details": str(e)}

    def check_company_legitimacy(self, company_name, text):
        if not company_name:
            return {"score": 50, "reason": "No company name detected."}
            
        company_key = company_name.lower()
        
        # Check against Knowledge Base (Fuzzy match simulation)
        matched_db = None
        for key in self.known_companies:
            if key in company_key:
                matched_db = self.known_companies[key]
                break
        
        # Check against Blacklist
        if any(bad in company_key for bad in self.blacklist):
             return {"score": 0, "reason": f"Company '{company_name}' found in Scam Blacklist."}

        # Email Domain Check (if email exists in text)
        email_pattern = r'[\w\.-]+@([\w\.-]+)'
        emails = re.findall(email_pattern, text)
        
        if matched_db:
            # If we know the company, check if the email matches their official domain
            if emails:
                for domain in emails:
                    if domain == matched_db["domain"]:
                        return {"score": 100, "reason": f"Verified: Email matches official {company_name} domain ({domain})."}
                    elif domain in ["gmail.com", "yahoo.com", "outlook.com"]:
                        return {"score": 20, "reason": f"High Risk: {company_name} does not use free email ({domain})."}
                    else:
                        return {"score": 40, "reason": f"Suspicious: Email domain ({domain}) does not match official {company_name} domain ({matched_db['domain']})."}
            return {"score": 80, "reason": f"Company '{company_name}' is a known legitimate entity."}
            
        else:
            return {"score": 50, "reason": f"Company '{company_name}' not in verified database. Proceed with caution."}

intel_engine = IntelligenceEngine()
