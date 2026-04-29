import sys
import os

# Add the project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

from backend.app.ml_engine import ml_engine

text = "Urgent hiring for Amazon. Pay registration fee of $50 to join immediately. Click bit.ly/scam link."
print("Predicting...")
try:
    result = ml_engine.predict(text)
    import pprint
    pprint.pprint(result)
except Exception as e:
    import traceback
    traceback.print_exc()
