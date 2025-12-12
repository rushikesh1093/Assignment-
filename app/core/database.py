from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

class DatabaseManager:
    client: AsyncIOMotorClient = None

    def connect(self):
        self.client = AsyncIOMotorClient(settings.MONGODB_URL)
        print("Connected to MongoDB")

    def close(self):
        if self.client:
            self.client.close()
            print("Closed MongoDB connection")

    def get_master_db(self):
        return self.client[settings.DATABASE_NAME]

    def get_org_db(self):
        # In this design, we use a single database with dynamic collections.
        # So this returns the same database instance as master_db.
        # If we were using separate databases per tenant, this would differ.
        return self.client[settings.DATABASE_NAME]

db = DatabaseManager()
