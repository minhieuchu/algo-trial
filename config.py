import os

SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("SERVER_PORT", 8080))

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

USES_RATE_LIMITER = (os.getenv("USES_RATE_LIMITER", "false") == "true")
