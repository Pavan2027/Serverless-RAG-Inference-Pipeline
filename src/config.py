import os

class Config:
    BEDROCK_REGION = os.environ.get("BEDROCK_REGION", "us-east-1")
    S3_BUCKET = os.environ.get("S3_BUCKET", "rag-index-bucket-default")
    FAISS_INDEX_KEY = os.environ.get("FAISS_INDEX_KEY", "faiss_index.zip")
    DYNAMODB_TABLE = os.environ.get("DYNAMODB_TABLE", "ConversationMemory")
    TOP_K = int(os.environ.get("TOP_K", "3"))
    LOCAL_INDEX_DIR = "/tmp/faiss_index"

config = Config()
