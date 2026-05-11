import os
import boto3
import zipfile
from langchain_community.vectorstores import FAISS
from langchain_aws import BedrockEmbeddings
from .config import config

# Global cache for warm starts
_vector_store = None

def get_vector_store():
    global _vector_store
    if _vector_store is not None:
        return _vector_store

    s3 = boto3.client('s3')
    
    if not os.path.exists(config.LOCAL_INDEX_DIR):
        os.makedirs(config.LOCAL_INDEX_DIR)
        
    local_zip_path = os.path.join("/tmp", config.FAISS_INDEX_KEY)
    
    try:
        print(f"Downloading index from s3://{config.S3_BUCKET}/{config.FAISS_INDEX_KEY}")
        s3.download_file(config.S3_BUCKET, config.FAISS_INDEX_KEY, local_zip_path)
        
        with zipfile.ZipFile(local_zip_path, 'r') as zip_ref:
            zip_ref.extractall(config.LOCAL_INDEX_DIR)
            
        embeddings = BedrockEmbeddings(
            region_name=config.BEDROCK_REGION,
            model_id="amazon.titan-embed-text-v2:0"
        )
        
        _vector_store = FAISS.load_local(
            config.LOCAL_INDEX_DIR, 
            embeddings,
            allow_dangerous_deserialization=True # We trust our own S3 bucket
        )
        return _vector_store
        
    except Exception as e:
        print(f"Error loading vector store: {e}")
        # Return a fallback or raise depending on preference. Here we raise.
        raise e

def get_retriever():
    vs = get_vector_store()
    return vs.as_retriever(search_kwargs={"k": config.TOP_K})
