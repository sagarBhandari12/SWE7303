"""Runtime configuration for the Booking Service (see user-service/app/config.py)."""
import os

SERVICE_NAME = "booking-service"
VERSION = os.getenv("APP_VERSION", "dev")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./bookings.db")
# Same signing key as the User Service, injected from AWS Secrets Manager.
JWT_SECRET = os.getenv("JWT_SECRET", "local-dev-only-secret-change-me-32bytes")
JWT_ALGORITHM = "HS256"
# On ECS this resolves through ECS Service Connect; in Docker Compose it is the
# Compose service name. Either way no IP address is hard-coded.
NOTIFICATION_URL = os.getenv("NOTIFICATION_URL", "http://notification-service:8000")
INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY", "local-dev-internal-key")
NOTIFICATION_TIMEOUT_SECONDS = float(os.getenv("NOTIFICATION_TIMEOUT_SECONDS", "2"))
# Fault injection for controlled rollback tests ONLY (empty in normal releases):
#   "unhealthy" -> /health returns 503, so ECS/ALB health checks fail (circuit breaker)
#   "errors"    -> /api/bookings/health returns 500 while /health stays healthy, so
#                  tasks look fine but users see 5xx (CloudWatch-alarm rollback)
FAULT_INJECTION = os.getenv("FAULT_INJECTION", "")
