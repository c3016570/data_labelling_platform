import os

class Config:
    # ----- FLASK ------------------------------------------------------------
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-change-in-prod')
    DEBUG      = os.getenv('DEBUG', 'true').lower() == 'true'
    HOST       = os.getenv('HOST', '127.0.0.1')
    PORT       = int(os.getenv('PORT', 5001))

    # ----- POSTGRESQL -------------------------------------------------------
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'postgresql://admin:secret@localhost:5432/labeling'

    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_POOL_SIZE           = 5
    SQLALCHEMY_POOL_TIMEOUT        = 30

    # ----- REDIS ----------------------------------------------------------
    REDIS_HOST                     = os.getenv('REDIS_HOST', 'localhost')
    REDIS_PORT                     = int(os.getenv('REDIS_PORT', 6379))
    REDIS_DB                       = int(os.getenv('REDIS_DB', 0))
    REDIS_URL                      = os.getenv('REDIS_URL', f'redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}')

    # cache TTLs (seconds)
    CACHE_TASK_TTL                 = int(os.getenv('CACHE_TASK_TTL', 300))       # 5 min per task
    CACHE_DEDUP_TTL                = int(os.getenv('CACHE_DEDUP_TTL', 86400))    # 24 hrs dedup window

    # pub / sub channel name    
    REDIS_CHANNEL                  = os.getenv('REDIS_CHANNEL', 'task_updates')


    # ----- CELERY ------------------------------------------------------
    CELERY_BROKER_URL              = os.getenv('CELERY_BROKER', f'redis://{REDIS_HOST}:{REDIS_PORT}/0')
    CELERY_RESULT_BACKEND          = os.getenv('CELERY_BACKEND', f'redis://{REDIS_HOST}:{REDIS_PORT}/1')
    CELERY_TASK_SERIALIZER         = 'json'
    CELERY_RESULT_SERIALIZER       = 'json'
    CELERY_ACCEPT_CONTENT          = ['json']
    CELERY_TIMEZONE                = 'Asia/Kolkata'     
    CELERY_CONCURRENCY             = int(os.getenv('CELERY_CONCURRENCY',2))      # tuned for i3

    # ----- MINIO -------------------------------------------------------------------------------------------
    MINIO_ENDPOINT                 = os.getenv('MINIO_ENDPOINT', 'localhost:9000')
    MINIO_ACCESS_KEY               = os.getenv('MINIO_ACCESS_KEY', 'minioadmn')
    MINIO_SECRET_KEY               = os.getenv('MINIO_SECRET_KEY', 'minioadmin123')
    MINIO_BUCKET                   = os.getenv('MINIO_BUCKET',   'labeling-data')
    MINIO_SECURE                   = os.getenv('MINIO_SECURE', 'false').lower() == 'true'
    MINIO_URL_EXPIRY               = int(os.getenv('MINIO_URL_EXPIRY', 3600))   # predesigned URL TTL


    # ----- OPENSTACK -----------------------------------------------------------------------------------------
    OS_AUTH_URL                    = os.getenv('OS_AUTH_URL',    'http://127.0.0.1:5000/v3')
    OS_USERNAME                    = os.getenv('OS_USERNAME',    'admin')
    OS_PASSWORD                    = os.getenv('OS_PASSWORD',    'password123')
    OS_PROJECT_NAME                = os.getenv('OS_PROJECT_NAME','admin')
    OS_USER_DOMAIN_ID              = os.getenv('OS_USER_DOMAIN_ID',      'default')
    OS_PROJECT_DOMAIN_ID           = os.getenv('OS_PROJECT_DOMAIN_ID','default')
    OS_REGION_NAME                 = os.getenv('OS_REGION_NAME',  'RegionOne')


    # Swift container
    SWIFT_CONTAINER                = os.getenv('SWIFT_CONTAINER',  'labeling-data')

    # ----- AI MODELS ------------------------------------------------------------------------------------------
    # device = -1 means CPU only - correct for your i3 ( no CUDA )

    AI_DEVICE                      = int(os.getenv('AI_DEVICE', -1))                            # -1 = CPU only
    IMAGE_MODEL                    = os.getenv('IMAGE_MODEL', 'google/mobilenet_v2_1.0_224')
    TEXT_MODEL                     = os.getenv('TEXT_MODEL', 'distilbert-base-uncased')
    MODEL_CACHE_DIR                = os.getenv('MODEL_CACHE_DIR', './models_cache')
    CONFIDENCE_THRESHOLD           = float(os.getenv('CONFIDENCE_THRESHOLD', 0.6))



    # ------ FILE UPLOADS --------------------------------------------------------------------------------------
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_UPLOAD_MB', 16)) * 1024 * 1024
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'txt', 'csv', 'json'}

    # ----- JWT AUTH ----------------------------------------------------------------------------------------------
    JWT_SECRET_KEY               = os.getenv('JWT_SECRET', 'jwt-secret-change-in-prod')
    JWT_ACCESS_TOKEN_EXPIRES     = int(os.getenv('JWT_ACCESS_EXPIRES', 3600))           # 1 HOUR
    JWT_REFRESH_TOKEN_EXPIRES    = int(os.getenv('JWT_REFRESH_EXPIRES', 604800))        # 7 days



class DevelopmentConfig(Config):
    DEBUG = True

    # sqlite fallback if postgres isn't running yet

    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'sqlite:///dev_labeling.db'
    )


class ProductionConfig(Config):
    DEBUG                 = False
    SQLALCHEMY_POOL_SIZE  = 20
    AI_DEVICE             = int(os.getenv('AI_DEVICE', -1))

class TestingConfig(Config):
    TESTING                   = True
    SQLALCHEMY_DATABASE_URI   = 'sqlite:///:memory:'
    CELERY_TASK_ALWAYS_EAGER  = True
    CACHE_TASK_TTL            = 5


# ----- CONFIG SELECTOR ---------------------------------------------------------------------------------------------------------

config = {
    'development' : DevelopmentConfig,
    'production'  : ProductionConfig,
    'testing'     : TestingConfig,
    'default'     : DevelopmentConfig

}


def get_config():
    env = os.getenv('FLASK_ENV', 'development')
    return config.get(env, DevelopmentConfig)
    