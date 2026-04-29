from backend.app.ml_engine import ml_engine

text = "Urgent hiring for Amazon. Pay registration fee of $50 to join immediately. Click bit.ly/scam link."
try:
    result = ml_engine.predict(text)
    print("Prediction Result:", result)
except Exception as e:
    import traceback
    traceback.print_exc()
