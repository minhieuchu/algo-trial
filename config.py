import os
from fastapi_mail import ConnectionConfig

from settings import email_setting

email_config = ConnectionConfig(
    MAIL_USERNAME=email_setting.mail_username,
    MAIL_PASSWORD=email_setting.mail_password,
    MAIL_FROM=email_setting.mail_from,
    MAIL_PORT=email_setting.mail_port,
    MAIL_SERVER=email_setting.mail_server,
    MAIL_FROM_NAME=email_setting.mail_from_name,
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)

SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("SERVER_PORT", 8080))

POSTGRESQL_HOST = os.getenv("POSTGRESQL_HOST", "localhost")
POSTGRESQL_PORT = int(os.getenv("POSTGRESQL_PORT", 5432))
POSTGRESQL_USERNAME = os.getenv("POSTGRESQL_USERNAME", "postgres")
POSTGRESQL_PASSWORD = os.getenv("POSTGRESQL_PASSWORD", "LuiCsf5LUikmnI7TGR")
POSTGRESQL_DBNAME = os.getenv("POSTGRESQL_DBNAME", "algo_trial")
SQLALCHEMY_DATABASE_URL = f"postgresql://{POSTGRESQL_USERNAME}:{POSTGRESQL_PASSWORD}@{POSTGRESQL_HOST}:{POSTGRESQL_PORT}/{POSTGRESQL_DBNAME}"

MONGODB_HOST = os.getenv("MONGODB_HOST", "localhost")
MONGODB_PORT = int(os.getenv("MONGODB_PORT", 27017))
MONGODB_DATABASE = os.getenv("MONGODB_DATABASE", "algo_trial")
MONGODB_DATABASE_TEST = os.getenv("MONGODB_DATABASE_TEST", "algo_trial_test")

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_REQUEST_QUEUE = "request_queue"

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", 5672))
RABBITMQ_USERNAME = os.getenv("RABBITMQ_USERNAME", "guest_user")
RABBITMQ_PASSWORD = os.getenv("RABBITMQ_PASSWORD", "guest_password")
RABBITMQ_REPORT_STATUS_QUEUE = "REPORT_STATUS"

RATE_LIMIT = (os.getenv("RATE_LIMIT", "false") == "true")
RATE_LIMIT_INTERVAL_KEY = "RATE_LIMIT_INTERVAL_KEY"
RATE_LIMIT_MAX_REQUESTS_KEY = "RATE_LIMIT_MAX_REQUESTS_KEY"
