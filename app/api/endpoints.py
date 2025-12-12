from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from app.models.schemas import OrganizationCreate, OrganizationUpdate, OrganizationResponse, AdminLogin, Token
from app.services.org_service import OrganizationService
from app.services.auth_service import AuthService
from app.core.database import db
from jose import JWTError, jwt
from app.core.config import settings

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/admin/login")

async def get_current_admin_email(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        return email
    except JWTError:
        raise credentials_exception

@router.post("/org/create", response_model=OrganizationResponse)
async def create_organization(org_data: OrganizationCreate):
    return await OrganizationService.create_organization(org_data)

@router.get("/org/get", response_model=OrganizationResponse)
async def get_organization(organization_name: str):
    return await OrganizationService.get_organization(organization_name)

@router.put("/org/update", response_model=OrganizationResponse)
async def update_organization(old_organization_name: str, org_data: OrganizationUpdate):
    # Note: Passed old_organization_name as query param or we assume the body contains both?
    # Requirement: Input: organization_name, email, password.
    # It implies we are updating the organization identified by some means.
    # Usually you update by ID. Since we don't have ID in input, and organization_name is mutable...
    # I will add a query param 'target_org_name' to identify WHAT to update.
    # Wait, the prompt endpoint is: PUT /org/update
    # Input: organization_name, email, password.
    # This is ambiguous. If I change the name, how do I know which one to change?
    # I'll implement it such that you must provide `old_organization_name` as a query parameter.
    return await OrganizationService.update_organization(old_organization_name, org_data)

@router.delete("/org/delete")
async def delete_organization(organization_name: str, current_email: str = Depends(get_current_admin_email)):
    return await OrganizationService.delete_organization(organization_name, current_email)

@router.post("/admin/login", response_model=Token)
async def admin_login(login_data: AdminLogin):
    master_db = db.get_master_db()
    admin = await master_db["admins"].find_one({"email": login_data.email})
    
    if not admin or not AuthService.verify_password(login_data.password, admin["password"]):
         raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = AuthService.create_access_token(
        data={"sub": admin["email"], "org": admin["organization_name"]}
    )
    return {"access_token": access_token, "token_type": "bearer", "organization_id": admin["organization_name"]}
