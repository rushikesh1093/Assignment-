# Organization Management Service

A FastAPI backend for managing organizations in a multi-tenant style architecture using MongoDB.

## Features
- **Organization Management**: Create, Read, Update, Delete (CRUD) organizations.
- **Dynamic Collections**: Automatically creates `org_<organization_name>` collections.
- **Admin Authentication**: JWT-based login for organization administrators.
- **Secure Handling**: Password hashing and secure token management.
- **Data Sync**: Automatically handles data migration when an organization is renamed.

## Architecture

This project uses a **Multi-Tenant with Shared Database** approach.
- **Master Database**: Stores global metadata (admin credentials, organization list) and per-tenant dynamic collections.
- **Dynamic Collections**: Each organization gets its own collection `org_<name>`.

### High Level Diagram

```mermaid
graph TD
    Client[Client App] --> API[FastAPI Service]
    API --> Auth[Auth Service]
    API --> OrgMgr[Organization Manager]
    
    OrgMgr --> MasterDB[(MongoDB Master)]
    
    subgraph Database
        MasterDB -- Contains --> Admins[Admin Collection]
        MasterDB -- Contains --> Orgs[Organizations Metadata]
        MasterDB -- Contains --> D1[org_OrgA Collection]
        MasterDB -- Contains --> D2[org_OrgB Collection]
    end
```

### Design Choices
1. **Single Database vs Multi-Database**:
    - *Choice*: Selected Single Database with Collection-per-Tenant.
    - *Reasoning*: Simpler to manage connections and reduced overhead for a massive number of small organizations compared to separate DBs. Easier to backup/restore collectively.
    - *Trade-off*: Less isolation than separate DBs; namespace collisions in collection names possible (mitigated by prefixing).

2. **Organization Update Strategy**:
    - *Choice*: Renaming an organization triggers a rename of the underlying collection.
    - *Reasoning*: Ensures data consistency and semantic correctness.
    - *Detail*: This is an atomic operation in MongoDB, ensuring safety.

## API Usage

- **Create Organization**: `POST /org/create`
- **Get Organization**: `GET /org/get?organization_name=...`
- **Update Organization**: `PUT /org/update?old_organization_name=...`
- **Delete Organization**: `DELETE /org/delete?organization_name=...`
- **Admin Login**: `POST /admin/login`

## Usage

1.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Run Application**
    ```bash
    uvicorn main:app --reload
    ```
    API Docs available at: `http://127.0.0.1:8000/docs`

3.  **Run Verification Script**
    ```bash
    python verify_script.py
    ```
