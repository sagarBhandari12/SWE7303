"""JWT verification. Tokens are issued by the User Service; this service only
verifies the signature and expiry, so it never needs the users database."""
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .config import JWT_ALGORITHM, JWT_SECRET

bearer = HTTPBearer(auto_error=False)


def current_claims(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    if creds is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token")
    try:
        return jwt.decode(creds.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token") from None


def require_role(role: str):
    def checker(claims: dict = Depends(current_claims)) -> dict:
        if claims.get("role") != role:
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"{role} role required")
        return claims
    return checker
