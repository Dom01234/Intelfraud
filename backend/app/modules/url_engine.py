import re
from urllib.parse import urlparse
import datetime

try:
    import whois
except ImportError:
    whois = None

class URLEngine:
    def __init__(self):
        # More robust URL pattern including potential defanged notation
        self.url_pattern = r'http[s]?://(?:[a-zA-Z0-9$-_@.&+!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        self.shortener_domains = [
            'bit.ly', 'tinyurl.com', 't.co', 'rebrand.ly', 'buff.ly', 'is.gd', 'goo.gl'
        ]
        self.suspicious_keywords = [
            'login', 'verify', 'update', 'secure', 'account', 'banking', 'payment',
            'offer', 'job-apply', 'career-portal'
        ]

    def refang_text(self, text):
        """Re-fanges URLs (e.g., converts [.] to .) for analysis."""
        if not text:
            return text
        # Common defanging patterns
        text = re.sub(r'\[\.\]', '.', text)
        text = re.sub(r'\(\.\)', '.', text)
        text = re.sub(r'\[dot\]', '.', text, flags=re.IGNORECASE)
        text = re.sub(r'hxxp', 'http', text, flags=re.IGNORECASE)
        return text
        
    def extract_urls(self, text):
        normalized_text = self.refang_text(text)
        return re.findall(self.url_pattern, normalized_text)
        
    def analyze_urls(self, text):
        urls = self.extract_urls(text)
        results = {
            "detected_urls": [],
            "link_safety_score": 1.0, # Start perfect, decrease for each issue
            "findings": []
        }
        
        if not urls:
            return results
            
        for url in urls:
            analysis = self._analyze_single_url(url)
            results["detected_urls"].append(analysis)
            
            # Aggregate score (simple average of individual URL safety)
            results["link_safety_score"] = min(results["link_safety_score"], analysis["safety_score"])
            if analysis["findings"]:
                results["findings"].extend(analysis["findings"])
                
        return results

    def _analyze_single_url(self, url):
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        path = parsed.path.lower()
        
        analysis = {
            "url": url,
            "domain": domain,
            "safety_score": 1.0,
            "is_https": url.lower().startswith("https://"),
            "is_shortened": any(s in domain for s in self.shortener_domains),
            "findings": []
        }
        
        # 1. Check HTTPS
        if not analysis["is_https"]:
            analysis["safety_score"] -= 0.2
            analysis["findings"].append(f"Unsecure connection (HTTP): {url}")
            
        # 2. Check URL Shorteners
        if analysis["is_shortened"]:
            analysis["safety_score"] -= 0.3
            analysis["findings"].append(f"Uses URL shortener (often used to hide phishing links): {domain}")
            
        # 3. Keyword analysis in domain/path
        for kw in self.suspicious_keywords:
            if kw in domain or kw in path:
                analysis["safety_score"] -= 0.15
                analysis["findings"].append(f"Suspicious keyword '{kw}' found in URL")
                
        # 4. Domain Length & Complexity (Basic DGA-like check)
        if len(domain) > 30:
            analysis["safety_score"] -= 0.1
            analysis["findings"].append("Unusually long domain name")
            
        # 5. WHOIS Analysis (if available)
        if whois:
            whois_data = self._get_whois_info(domain)
            analysis["whois"] = whois_data
            if whois_data["age_days"] < 30 and whois_data["age_days"] > 0:
                analysis["safety_score"] -= 0.4
                analysis["findings"].append(f"Domain is very new ({whois_data['age_days']} days old)")
            elif whois_data["age_days"] == 0 and whois_data["status"] == "Error":
                 analysis["findings"].append(f"Could not verify domain age: {whois_data['details']}")

        # Ensure score stays within [0, 1]
        analysis["safety_score"] = max(0.0, min(1.0, analysis["safety_score"]))
        return analysis

    def _get_whois_info(self, domain):
        try:
            w = whois.whois(domain)
            creation_date = w.creation_date
            
            if isinstance(creation_date, list):
                creation_date = creation_date[0]
                
            if not creation_date:
                return {"age_days": 0, "status": "Unknown", "details": "Whois data hidden"}
            
            # Handle potential string format from some whois servers
            if not isinstance(creation_date, datetime.datetime):
                try:
                    from dateutil import parser
                    creation_date = parser.parse(str(creation_date))
                except Exception:
                    # If we can't parse it, just return unknown age
                    return {"age_days": 0, "status": "Unknown", "details": f"Unparseable date: {creation_date}"}
            
            now = datetime.datetime.now()
            # Ensure both are naive or both are aware
            if creation_date.tzinfo is not None:
                now = datetime.datetime.now(creation_date.tzinfo)
                
            age = (now - creation_date).days
            
            return {
                "age_days": age,
                "creation_date": creation_date.strftime("%Y-%m-%d") if creation_date else None,
                "status": "Verified"
            }
        except Exception as e:
            return {"age_days": 0, "status": "Error", "details": str(e)}

url_engine = URLEngine()
