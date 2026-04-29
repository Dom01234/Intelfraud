import re

class TransactionEngine:
    def __init__(self):
        # Common payment patterns
        self.upi_pattern = r'[a-zA-Z0-9.\-_]{2,256}@[a-zA-Z]{2,64}'
        self.bank_acc_pattern = r'\b\d{9,18}\b'
        self.ifsc_pattern = r'[A-Z]{4}0[A-Z0-9]{6}'
        self.crypto_patterns = {
            'btc': r'\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b',
            'eth': r'\b0x[a-fA-F0-9]{40}\b',
            'usdt': r'\bT[A-Za-z1-9]{33}\b'
        }
        
    def analyze(self, text):
        results = {
            "detected_upi": [],
            "detected_bank_accounts": [],
            "detected_crypto": [],
            "payment_risk_score": 0.0,
            "findings": []
        }
        
        # Detect UPI
        upis = re.findall(self.upi_pattern, text)
        if upis:
            results["detected_upi"] = upis
            results["findings"].append(f"Detected UPI ID(s): {', '.join(upis)}")
            results["payment_risk_score"] += 0.4 * len(upis)
            
        # Detect Bank Accounts
        bank_accs = re.findall(self.bank_acc_pattern, text)
        if bank_accs:
            # Simple heuristic: often near IFSC or keywords
            if re.search(r'IFSC|Bank|Account|Transfer', text, re.I):
                results["detected_bank_accounts"] = bank_accs
                results["findings"].append(f"Detected potential bank account(s): {', '.join(bank_accs)}")
                results["payment_risk_score"] += 0.5
                
        # Detect Crypto
        for coin, pattern in self.crypto_patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                results["detected_crypto"].extend([(coin, m) for m in matches])
                results["findings"].append(f"Detected {coin.upper()} address: {matches[0]}")
                results["payment_risk_score"] += 0.7
                
        # Cap the risk score
        results["payment_risk_score"] = min(results["payment_risk_score"], 1.0)
        
        return results

transaction_engine = TransactionEngine()
