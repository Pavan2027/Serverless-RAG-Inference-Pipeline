import json
import sys
import os

# Add the parent directory to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.lambda_handler import lambda_handler

def main():
    print("Testing Lambda Handler Locally")
    print("-" * 30)
    
    question = "What is the policy on password length and rotation?"
    
    event = {
        "body": json.dumps({
            "question": question,
            "session_id": "local-test-session-123"
        })
    }
    
    context = {} # Mock context
    
    print(f"Question: {question}")
    print("Invoking handler...")
    
    try:
        response = lambda_handler(event, context)
        
        print("\nResponse Status Code:", response["statusCode"])
        print("\nResponse Body:")
        
        body = json.loads(response["body"])
        print(json.dumps(body, indent=2))
        
    except Exception as e:
        print(f"\nError invoking handler: {e}")

if __name__ == "__main__":
    main()
