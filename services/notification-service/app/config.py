"""Runtime configuration for the Notification Service."""
import os

SERVICE_NAME = "notification-service"
VERSION = os.getenv("APP_VERSION", "dev")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./notifications.db")
JWT_SECRET = os.getenv("JWT_SECRET", "local-dev-only-secret-change-me-32bytes")
JWT_ALGORITHM = "HS256"
# Shared secret for service-to-service calls (Booking -> Notification),
# injected from AWS Secrets Manager on ECS.
INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY", "local-dev-internal-key")
