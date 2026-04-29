import sys
import os

# Add the project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

from backend.app.ml_engine import ml_engine

test_links = [
    "🔗 https://careers-globaljobs-secure[.]com/verify-payment",
    "🔗 https://job-confirmation-portal[.]net/login"
]

print("Testing defanged URLs...")
for link in test_links:
    print(f"\nAnalyzing: {link}")
    try:
        result = ml_engine.predict(link)
        print(f"Verdict: {result['final_verdict']}")
        print(f"Risk Score: {result['scam_risk_score']}%")
        print(f"Detected URLs: {result['url_analysis']['detected_urls']}")
        print(f"Findings: {result['explanation']}")
    except Exception as e:
        import traceback
        traceback.print_exc()
