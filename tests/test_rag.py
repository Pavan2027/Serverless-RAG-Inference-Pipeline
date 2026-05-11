import pytest
from unittest.mock import patch, MagicMock

# We need to mock boto3 heavily before importing rag_pipeline 
# because it initializes BedrockEmbeddings at module level in some cases
with patch('boto3.client'), patch('boto3.Session'):
    from src.rag_pipeline import generate_response

@patch('src.rag_pipeline.get_rag_chain')
def test_generate_response(mock_get_chain):
    # Setup mock chain
    mock_chain = MagicMock()
    mock_doc = MagicMock()
    mock_doc.page_content = "This is a long test document content that should be truncated..."
    mock_doc.metadata = {"source": "test.txt"}
    
    mock_chain.invoke.return_value = {
        "answer": "The answer is 42.",
        "source_documents": [mock_doc]
    }
    
    mock_get_chain.return_value = mock_chain
    
    # Call function
    result = generate_response("What is the answer?", "test-session")
    
    # Assertions
    assert result["answer"] == "The answer is 42."
    assert len(result["sources"]) == 1
    assert result["sources"][0]["source"] == "test.txt"
    assert "This is a long test" in result["sources"][0]["content"]
    
    mock_get_chain.assert_called_once_with("test-session")
    mock_chain.invoke.assert_called_once_with({"question": "What is the answer?"})
