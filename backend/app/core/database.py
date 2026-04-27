from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING, TEXT
from app.core.config import get_settings

settings = get_settings()

client: AsyncIOMotorClient = None
db = None


async def connect_db():
    global client, db
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.DB_NAME]
    await create_indexes()
    print(f"Connected to MongoDB: {settings.DB_NAME}")


async def close_db():
    global client
    if client:
        client.close()
        print("MongoDB connection closed")


async def create_indexes():
    """Create optimized indexes for product collection."""
    products = db["products"]

    # Text index on name for full-text search
    await products.create_index([("name", TEXT)], name="name_text_index")

    # Index on category for filter queries
    await products.create_index([("category", ASCENDING)], name="category_index")

    # Compound index on name + category for combined queries
    await products.create_index(
        [("name", ASCENDING), ("category", ASCENDING)],
        name="name_category_compound_index",
    )

    # Index on createdAt for sorting
    await products.create_index([("createdAt", ASCENDING)], name="created_at_index")

    # Unique index on email for users
    users = db["users"]
    await users.create_index([("email", ASCENDING)], unique=True, name="email_unique_index")

    print("Database indexes created successfully")


def get_db():
    return db
