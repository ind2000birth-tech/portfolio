import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'supersecretkey-change-in-production')
    
    # Supabase PostgreSQL
    DB_USER = os.environ.get('POSTGRES_USER', 'postgres')
    DB_PASSWORD = os.environ.get('POSTGRES_PASSWORD', 'MRgOkaunZWN0h5gA')
    DB_HOST = os.environ.get('POSTGRES_HOST', 'db.rlxnqrhlazcaxijsfnat.supabase.co')
    DB_NAME = os.environ.get('POSTGRES_DATABASE', 'postgres')
    
    SQLALCHEMY_DATABASE_URI = (
        f"postgresql://{DB_USER}.rlxnqrhlazcaxijsfnat:{DB_PASSWORD}"
        f"@aws-1-us-east-1.pooler.supabase.com:6543/{DB_NAME}"
        f"?sslmode=require"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
        'connect_args': {
            'sslmode': 'require',
            'connect_timeout': 10,
        }
    }
    
    # Email config (Gmail SMTP)
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', 'ind2000birth@gmail.com')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', '')
    ADMIN_EMAIL = 'ind2000birth@gmail.com'
    
    # Project Image Upload
    UPLOAD_FOLDER = os.path.join('static', 'uploads', 'projects')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB
    
    # Admin credentials
    ADMIN_USERNAME = 'admin'
    ADMIN_PASSWORD = 'admin123'
