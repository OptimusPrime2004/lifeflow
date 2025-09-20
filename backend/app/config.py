import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'a-very-secret-key-you-should-change'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'postgresql://postgres:your_password@localhost:5432/transplant_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL') or 'redis://localhost:6379/0'
    CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND') or 'redis://localhost:6379/0'
    GOOGLE_MAPS_API_KEY = 'AIzaSyCL96Np54WrA24H7eiv28Np41tqei8vN-I'
    GEMINI_API_KEY = 'AIzaSyAmEU5qsBOfhACYjFllFnOoTF2lKbMoamw'