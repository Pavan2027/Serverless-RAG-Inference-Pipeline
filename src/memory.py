from langchain_community.chat_message_histories import DynamoDBChatMessageHistory
from langchain.memory import ConversationBufferMemory
import boto3
from .config import config

def get_memory(session_id: str):
    history = DynamoDBChatMessageHistory(
        table_name=config.DYNAMODB_TABLE,
        session_id=session_id,
        boto3_session=boto3.Session()
    )
    
    return ConversationBufferMemory(
        memory_key="chat_history",
        chat_memory=history,
        return_messages=True,
        output_key="answer"
    )
