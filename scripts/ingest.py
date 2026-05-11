import os
import sys
import boto3
import zipfile
import tempfile
from glob import glob

# Add the parent directory to sys.path so we can import src.config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_aws import BedrockEmbeddings
from langchain_community.vectorstores import FAISS
from src.config import config

def load_documents(docs_dir="docs"):
    documents = []
    
    # Load Text files
    for filepath in glob(os.path.join(docs_dir, "*.txt")):
        print(f"Loading {filepath}...")
        loader = TextLoader(filepath)
        documents.extend(loader.load())
        
    # Load PDF files if any
    for filepath in glob(os.path.join(docs_dir, "*.pdf")):
        print(f"Loading {filepath}...")
        loader = PyPDFLoader(filepath)
        documents.extend(loader.load())
        
    return documents

def main():
    print("Starting ingestion process...")
    docs = load_documents()
    
    if not docs:
        print("No documents found in docs/ directory!")
        return
        
    print(f"Loaded {len(docs)} documents.")
    
    # Split documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=512,
        chunk_overlap=64,
        separators=["\n\n", "\n", " ", ""]
    )
    chunks = text_splitter.split_documents(docs)
    print(f"Split into {len(chunks)} chunks.")
    
    # Initialize embeddings
    print(f"Initializing Bedrock embeddings (Region: {config.BEDROCK_REGION})...")
    embeddings = BedrockEmbeddings(
        region_name=config.BEDROCK_REGION,
        model_id="amazon.titan-embed-text-v2:0"
    )
    
    # Build FAISS index
    print("Building FAISS index (this may take a moment)...")
    vector_store = FAISS.from_documents(chunks, embeddings)
    
    # Save local FAISS index temporarily
    with tempfile.TemporaryDirectory() as temp_dir:
        print(f"Saving index locally to {temp_dir}...")
        vector_store.save_local(temp_dir)
        
        # Zip the index files
        zip_filepath = os.path.join(temp_dir, "faiss_index.zip")
        with zipfile.ZipFile(zip_filepath, 'w') as zip_ref:
            for root, _, files in os.walk(temp_dir):
                for file in files:
                    if file != "faiss_index.zip": # Don't zip the zip itself
                        file_path = os.path.join(root, file)
                        # Archive name is just the file name
                        zip_ref.write(file_path, file)
                        
        # Upload to S3
        print(f"Uploading index to s3://{config.S3_BUCKET}/{config.FAISS_INDEX_KEY}...")
        try:
            s3_client = boto3.client('s3')
            s3_client.upload_file(zip_filepath, config.S3_BUCKET, config.FAISS_INDEX_KEY)
            print("✅ Upload complete!")
        except Exception as e:
            print(f"❌ Failed to upload to S3: {e}")
            print(f"Please ensure the bucket '{config.S3_BUCKET}' exists and you have permissions.")

if __name__ == "__main__":
    main()
