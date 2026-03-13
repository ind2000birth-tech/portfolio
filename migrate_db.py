from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
import os

# Hardcoded pooler URI for migration
POOLER_URI = "postgresql://postgres.rlxnqrhlazcaxijsfnat:MRgOkaunZWN0h5gA@aws-1-us-east-1.pooler.supabase.com:6543/postgres?sslmode=require"

def migrate():
    # Create a minimal app for migration
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = POOLER_URI
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db = SQLAlchemy(app)
    
    with app.app_context():
        try:
            print("Adding 'job_role' column to 'reference_contacts' table via pooler...")
            db.session.execute(text("ALTER TABLE reference_contacts ADD COLUMN IF NOT EXISTS job_role VARCHAR(200);"))
            db.session.commit()
            print("Migration successful!")
        except Exception as e:
            db.session.rollback()
            print(f"Migration failed: {e}")

if __name__ == "__main__":
    migrate()
