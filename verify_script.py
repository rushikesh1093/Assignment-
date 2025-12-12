import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"

def log(msg, data=None):
    print(f"\n[TEST] {msg}")
    if data:
        print(json.dumps(data, indent=2))

def test_flow():
    # 1. Create Organization
    org_name = f"TestOrg_{int(time.time())}"
    org_data = {
        "organization_name": org_name,
        "email": f"admin_{org_name}@example.com",
        "password": "securepassword123"
    }
    
    log("Creating Organization...", org_data)
    resp = requests.post(f"{BASE_URL}/org/create", json=org_data)
    if resp.status_code != 200:
        log("Failed to create org", resp.text)
        return
    log("Organization Created", resp.json())

    # 2. Login as Admin
    login_data = {
        "email": org_data["email"],
        "password": org_data["password"]
    }
    
    log("Logging in as Admin...", login_data)
    resp = requests.post(f"{BASE_URL}/admin/login", json=login_data)
    if resp.status_code != 200:
        log("Login Failed", resp.text)
        return
    token = resp.json()["access_token"]
    log("Login Success", resp.json())

    # 3. Get Organization
    log(f"Fetching Organization: {org_name}")
    resp = requests.get(f"{BASE_URL}/org/get", params={"organization_name": org_name})
    log("Organization Details", resp.json())

    # 4. Update Organization
    new_org_name = f"{org_name}_Updated"
    update_data = {
        "organization_name": new_org_name,
        "email": org_data["email"], # Keeping same email
        "password": "newpassword123"
    }
    log(f"Updating Organization from {org_name} to {new_org_name}...", update_data)
    # Note: query param old_organization_name
    resp = requests.put(f"{BASE_URL}/org/update?old_organization_name={org_name}", json=update_data)
    if resp.status_code != 200:
        log("Update Failed", resp.text)
        return
    log("Update Success", resp.json())

    # 5. Get Organization (New Name)
    log(f"Fetching Updated Organization: {new_org_name}")
    resp = requests.get(f"{BASE_URL}/org/get", params={"organization_name": new_org_name})
    log("Organization Details", resp.json())

    # 6. Delete Organization
    headers = {"Authorization": f"Bearer {token}"} # Wait, password changed!
    
    # Need to relogin with new password? 
    # Actually, the token might still be valid based on expiration, BUT the verify logic checks DB?
    # Our `get_current_admin_email` only decodes the token. It doesn't check DB password.
    # So the old token should still work for IDENTITY.
    # However, if we wanted to be strict we'd check `sub` against DB.
    
    log(f"Deleting Organization: {new_org_name}")
    resp = requests.delete(f"{BASE_URL}/org/delete", params={"organization_name": new_org_name}, headers=headers)
    if resp.status_code != 200:
        log("Delete Failed", resp.text)
        return
    log("Delete Success", resp.json())

if __name__ == "__main__":
    try:
        # Simple check if server is up
        requests.get(BASE_URL)
        test_flow()
    except Exception as e:
        print("Server might not be running. Error:", e)
        print("Please run: uvicorn main:app --reload")
