import json
import logging
from src.rag_pipeline import generate_response

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    logger.info(f"Received event: {json.dumps(event)}")
    
    try:
        # For HTTP APIs, the body is usually a JSON string
        body = event.get('body', '{}')
        if isinstance(body, str):
            body = json.loads(body)
            
        question = body.get("question")
        session_id = body.get("session_id", "default_session")
        
        if not question:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Missing 'question' in request body"})
            }
            
        logger.info(f"Processing question for session: {session_id}")
        
        # Run the RAG pipeline
        result = generate_response(question, session_id)
        
        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({
                "answer": result["answer"],
                "sources": result["sources"],
                "session_id": session_id
            })
        }
        
    except Exception as e:
        logger.error(f"Error processing request: {e}", exc_info=True)
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)})
        }
