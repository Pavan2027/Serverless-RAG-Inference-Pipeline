import json
import pytest
from unittest.mock import patch, MagicMock
from src.lambda_handler import lambda_handler

@patch('src.lambda_handler.generate_response')
def test_lambda_handler_success(mock_generate_response):
    # Setup mock
    mock_generate_response.return_value = {
        "answer": "Passwords must be 14 chars.",
        "sources": [{"source": "sample_policy.txt", "content": "Passwords must be at least 14 characters long..."}]
    }
    
    # Create mock event
    event = {
        "body": json.dumps({
            "question": "How long should passwords be?",
            "session_id": "test-session-abc"
        })
    }
    
    # Call handler
    response = lambda_handler(event, {})
    
    # Assertions
    assert response["statusCode"] == 200
    
    body = json.loads(response["body"])
    assert body["answer"] == "Passwords must be 14 chars."
    assert body["session_id"] == "test-session-abc"
    assert len(body["sources"]) == 1
    
    # Verify mock was called correctly
    mock_generate_response.assert_called_once_with("How long should passwords be?", "test-session-abc")

def test_lambda_handler_missing_question():
    event = {
        "body": json.dumps({
            "session_id": "test-session-abc"
        })
    }
    
    response = lambda_handler(event, {})
    
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "error" in body
