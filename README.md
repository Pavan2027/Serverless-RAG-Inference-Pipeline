# Serverless RAG Inference Pipeline

This repository contains a production-ready, fully serverless Retrieval-Augmented Generation (RAG) backend powered by AWS. It uses **LangChain**, **Amazon Bedrock (Claude 3 Haiku & Titan Embeddings)**, **FAISS**, and **DynamoDB**.

## Architecture Overview

1. **API Gateway** provides a RESTful endpoint for the client.
2. **AWS Lambda** acts as the compute layer, running the LangChain orchestrator.
3. **FAISS** vector store is loaded from S3 to `/tmp` for sub-second retrieval.
4. **Amazon Bedrock** handles the LLM generation (Claude 3 Haiku) and embeddings (Titan v2).
5. **DynamoDB** stores per-session chat history, enabling seamless conversational memory.

---

## 🚀 Deployment Guide

### Prerequisites
1. **AWS CLI v2** configured with your credentials.
2. **AWS SAM CLI** installed.
3. **Python 3.11** installed.
4. **Bedrock Model Access**: In the AWS Console, go to Bedrock -> Model access and enable:
   - Anthropic Claude 3 Haiku
   - Amazon Titan Text Embeddings V2

### 1. Setup Environment
```bash
make setup
```

### 2. Ingest Documents
Place your private documents (PDFs, TXTs) in the `docs/` folder (a sample policy is provided). Then run:
```bash
make ingest
```
*Note: The ingest script automatically creates an S3 bucket or uploads to your default configured bucket, and uploads the `faiss_index.zip`.*

### 3. Deploy Infrastructure
Deploy the SAM stack (Lambda, API Gateway, DynamoDB, S3 permissions):
```bash
make build
make deploy
```
*Note the `ApiUrl` output from the deploy step.*

### 4. Run the Streamlit UI
```bash
make ui
```
Once the UI opens in your browser, paste your `ApiUrl` into the sidebar settings and start chatting!

---

## 🧪 Testing Locally

You can test the Lambda handler locally without deploying:
```bash
make test-local
```

You can run the unit tests via pytest:
```bash
pytest tests/
```