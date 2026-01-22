import os

class Config:
    # MongoDB Configuration
    MONGO_URI = "mongodb://localhost:27017/CentreFormation3"
    
    # Security
    SECRET_KEY = "centre_formation_secret_key_2024"
    
    # File upload
    UPLOAD_FOLDER = 'data'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Application settings
    DEBUG = True
    TESTING = False
    
    # MongoDB User for authentication (Exercise 9)
    MONGO_USERNAME = "admin_centre"
    MONGO_PASSWORD = "secure_password_123"
    MONGO_AUTH_SOURCE = "admin"
    
    # Enable/disable features
    ENABLE_EXPORT = True
    ENABLE_IMPORT = True
    ENABLE_AUTHENTICATION = True