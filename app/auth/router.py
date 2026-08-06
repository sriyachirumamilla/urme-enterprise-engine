from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import text
import jwt
from datetime import datetime, timedelta
from passlib.context import CryptContext

from app.core.database import get_db, engine, Base
from app.core.config import settings
from app.core.auth_models import Tenant, User
from pydantic import BaseModel, EmailStr

router = APIRouter(prefix="/auth", tags=["Authentication & Tenants"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class TenantRegisterRequest(BaseModel):
    company_name: str
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

def create_tokens(user_id: str, schema_name: str):
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt.encode(
        {"sub": str(user_id), "schema_name": schema_name, "exp": datetime.utcnow() + access_token_expires},
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    refresh_token = jwt.encode(
        {"sub": str(user_id), "schema_name": schema_name, "exp": datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)},
        settings.REFRESH_SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return access_token, refresh_token

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register_tenant(payload: TenantRegisterRequest, db: AsyncSession = Depends(get_db)):
    schema_name = f"tenant_{payload.company_name.lower().strip().replace(' ', '_')}"
    
    
    existing_tenant = await db.execute(select(Tenant).where(Tenant.schema_name == schema_name))
    if existing_tenant.scalars().first():
        raise HTTPException(status_code=400, detail="Tenant organization already exists")

    
    new_tenant = Tenant(name=payload.company_name, schema_name=schema_name)
    db.add(new_tenant)
    await db.flush()

    hashed_pw = pwd_context.hash(payload.password)
    new_user = User(email=payload.email, hashed_password=hashed_pw, tenant_id=new_tenant.id)
    db.add(new_user)
    
    
    await db.execute(text(f"CREATE SCHEMA IF NOT EXISTS {schema_name}"))
    await db.commit()

    
    async with engine.connect() as conn:
        await conn.execute(text(f"SET search_path TO {schema_name}"))
        await conn.commit()
        await conn.run_sync(Base.metadata.create_all)

    
    return {"message": "Tenant registered successfully", "schema": schema_name}

@router.post("/login")
async def login(payload: LoginRequest, response: Response, db: AsyncSession = Depends(get_db)):
    user_result = await db.execute(select(User).where(User.email == payload.email))
    user = user_result.scalars().first()
    
    if not user or not pwd_context.verify(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    tenant_result = await db.execute(select(Tenant).where(Tenant.id == user.tenant_id))
    tenant = tenant_result.scalars().first()

    access_token, refresh_token = create_tokens(user.id, tenant.schema_name)

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
    )

    return {"access_token": access_token, "token_type": "bearer"}