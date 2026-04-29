import sqlite3

db_path = "backend/data/scams.db"

def migrate():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get existing columns
    cursor.execute("PRAGMA table_info(scam_cases)")
    columns = [info[1] for info in cursor.fetchall()]
    
    new_columns = {
        "extracted_company": "TEXT",
        "company_legitimacy_score": "FLOAT",
        "financial_fraud_signal": "BOOLEAN",
        "domain_age_days": "INTEGER"
    }
    
    for col, dtype in new_columns.items():
        if col not in columns:
            print(f"Adding column {col}...")
            try:
                cursor.execute(f"ALTER TABLE scam_cases ADD COLUMN {col} {dtype}")
            except Exception as e:
                print(f"Error adding {col}: {e}")
        else:
            print(f"Column {col} already exists.")
            
    conn.commit()
    conn.close()
    print("Migration complete.")

if __name__ == "__main__":
    migrate()
