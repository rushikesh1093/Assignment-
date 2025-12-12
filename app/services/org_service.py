from app.core.database import db
from app.models.schemas import OrganizationCreate, OrganizationUpdate
from app.services.auth_service import AuthService
from fastapi import HTTPException, status
from pymongo.errors import DuplicateKeyError

class OrganizationService:
    @staticmethod
    async def create_organization(org_data: OrganizationCreate):
        master_db = db.get_master_db()
        org_collection = master_db["organizations"]

        # Validate organization name existence
        existing_org = await org_collection.find_one({"organization_name": org_data.organization_name})
        if existing_org:
            raise HTTPException(status_code=400, detail="Organization already exists")

        # Create dynamic collection name
        dynamic_collection_name = f"org_{org_data.organization_name}"
        
        # Create Admin User in Master DB (or should it be in the Org Collection? Guide says Master DB stores Admin credentials)
        # "Master Database Should store: ... Admin user credentials (securely hashed)"
        admin_collection = master_db["admins"]
        
        # Check if admin email already exists globally (optional, but good practice)
        existing_admin = await admin_collection.find_one({"email": org_data.email})
        if existing_admin:
             raise HTTPException(status_code=400, detail="Admin email already registered")

        hashed_password = AuthService.get_password_hash(org_data.password)
        
        # Create Dynamic Collection (implicitly created when inserting data, or explicitly)
        # We will create it explicitly to ensure it exists even if empty
        try:
            await master_db.create_collection(dynamic_collection_name)
        except Exception as e:
            # Collection might already exist if we are retrying? handling gracefully
            pass

        # Metadata to store
        org_doc = {
            "organization_name": org_data.organization_name,
            "collection_name": dynamic_collection_name,
            "admin_email": org_data.email
        }
        await org_collection.insert_one(org_doc)

        admin_doc = {
            "email": org_data.email,
            "password": hashed_password,
            "organization_name": org_data.organization_name
        }
        await admin_collection.insert_one(admin_doc)

        return org_doc

    @staticmethod
    async def get_organization(organization_name: str):
        master_db = db.get_master_db()
        org = await master_db["organizations"].find_one({"organization_name": organization_name})
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        return org

    @staticmethod
    async def update_organization(old_org_name: str, org_data: OrganizationUpdate):
        # NOTE: Requirements say:
        # Input: organization_name, email, password
        # Expected Behavior: Validate org name unique (if changed), 
        # Dynamically handle new collection creation and sync data.
        
        master_db = db.get_master_db()
        org_collection = master_db["organizations"]
        admin_collection = master_db["admins"]
        
        # Check if org exists
        existing_org = await org_collection.find_one({"organization_name": old_org_name})
        if not existing_org:
            raise HTTPException(status_code=404, detail="Organization to update not found")

        # Logic if organization_name changes
        if org_data.organization_name != old_org_name:
            # Check if new name exists
            if await org_collection.find_one({"organization_name": org_data.organization_name}):
                raise HTTPException(status_code=400, detail="New organization name already exists")
                
            # Create new collection
            new_collection_name = f"org_{org_data.organization_name}"
            old_collection_name = f"org_{old_org_name}"
            
            # Sync Data: Rename collection (easiest way to sync)
            # MongoDB supports renameCollection
            try:
                await master_db[old_collection_name].rename(new_collection_name)
            except Exception as e:
                # If old collection didn't exist for some reason, just create new
                await master_db.create_collection(new_collection_name)
            
            # Update Metadata
            await org_collection.update_one(
                {"organization_name": old_org_name},
                {"$set": {
                    "organization_name": org_data.organization_name,
                    "collection_name": new_collection_name,
                    "admin_email": org_data.email
                }}
            )
            
            # Update Admin
            hashed_password = AuthService.get_password_hash(org_data.password)
            await admin_collection.update_one(
                {"organization_name": old_org_name},
                {"$set": {
                    "organization_name": org_data.organization_name,
                    "email": org_data.email,
                    "password": hashed_password
                }}
            )
        else:
            # Only update admin details if org name is same
            hashed_password = AuthService.get_password_hash(org_data.password)
            await admin_collection.update_one(
                 {"organization_name": old_org_name},
                 {"$set": {
                    "email": org_data.email,
                    "password": hashed_password
                 }}
            )
            # Update org metadata just in case email changed
            await org_collection.update_one(
                {"organization_name": old_org_name},
                {"$set": {"admin_email": org_data.email}}
            )

        return await org_collection.find_one({"organization_name": org_data.organization_name})

    @staticmethod
    async def delete_organization(organization_name: str, requester_email: str):
        master_db = db.get_master_db()
        org_collection = master_db["organizations"]
        admin_collection = master_db["admins"]
        
        # Verify requester is the admin of this org
        admin = await admin_collection.find_one({"email": requester_email})
        if not admin or admin.get("organization_name") != organization_name:
             raise HTTPException(status_code=403, detail="Not authorized to delete this organization")

        # Delete Collection
        collection_name = f"org_{organization_name}"
        await master_db[collection_name].drop()

        # Delete Metadata
        await org_collection.delete_one({"organization_name": organization_name})
        
        # Delete Admin
        await admin_collection.delete_one({"email": requester_email})

        return {"status": "User and Organization Deleted"}
