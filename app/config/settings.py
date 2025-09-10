import os
from dotenv import load_dotenv
load_dotenv()

# JWT_SECRET="your_very_secret_key"
# JWT_ALGORITHM="HS256"
# JWT_EXPIRATION_MINUTES= 30

JWT_SECRET = os.getenv("JWT_SECRET", "supersecretkey")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_MINUTES = int(os.getenv("JWT_EXPIRATION_MINUTES", "100"))

MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://bharathneyyila89_db_user:9VRGs7l3bwBHhHYs@project.qbywvdl.mongodb.net/")