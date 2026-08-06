from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
import jwt
from app.core.config import settings

class TenantSchemaMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        public_paths = [
            "/docs", "/redoc", "/openapi.json", 
            "/api/v1/auth/register", "/api/v1/auth/login", "/health"
        ]
        if request.url.path in public_paths:
            return await call_next(request)

        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return JSONResponse(status_code=401, content={"detail": "Missing authentication token"})

        token = auth_header.split(" ")[1]
        
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            schema_name = payload.get("schema_name")
            if not schema_name:
                return JSONResponse(status_code=403, content={"detail": "Tenant schema missing in token"})
            
            # Attach schema name to request state
            request.state.tenant_schema = schema_name
            
        except jwt.PyJWTError:
            return JSONResponse(status_code=401, content={"detail": "Invalid token"})

        response = await call_next(request)
        return response