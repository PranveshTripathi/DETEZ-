import pymongo
import os
from dotenv import load_dotenv
from LOG.logger import LogGenerator

# Load environment variables
load_dotenv("Database/ENVIRONMENT/.env")

# Initialize logger
logger = LogGenerator.log_generator()
logger.info("Dependencies loaded properly")

class DBLoader:
    @staticmethod
    def connect():
        try:
            logger.info("Connecting to MongoDB")
            mongodb_url = os.getenv("MONGODB_URL")
            client = pymongo.MongoClient(mongodb_url)
            logger.info("MongoDB connection established")
            return client

        except Exception as e:
            logger.error(f"MongoDB connection failed: {e}", exc_info=True)
