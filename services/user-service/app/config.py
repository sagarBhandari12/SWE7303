"""Runtime configuration, read from environment variables.

Twelve-factor style: the same image runs locally (Docker Compose), in Jenkins
integration tests and on ECS Fargate; only the environment differs. On AWS the
secret values (DATABASE_URL, JWT_SECRET) are injected by ECS from AWS Secrets
Manager, so they never appear in the image, the Jenkinsfile or Git.
"""
import os

SERVICE_NAME = "user-service"
VERSION = os.getenv("APP_VERSION", "dev")  # set to the Git SHA at build time
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./users.db")
JWT_SECRET = os.getenv("JWT_SECRET", "local-dev-only-secret-change-me-32bytes")
JWT_ALGORITHM = "HS256"
JWT_TTL_MINUTES = int(os.getenv("JWT_TTL_MINUTES", "60"))
# OWASP Password Storage Cheat Sheet recommends 600,000 iterations for
# PBKDF2-HMAC-SHA256. Tests lower this value to keep the suite fast.
PBKDF2_ITERATIONS = int(os.getenv("PBKDF2_ITERATIONS", "600000"))
