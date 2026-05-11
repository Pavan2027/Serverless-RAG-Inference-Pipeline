from langchain.chains import ConversationalRetrievalChain
from langchain_aws import ChatBedrock
from .vector_store import get_retriever
from .memory import get_memory
from .config import config

def get_rag_chain(session_id: str):
    llm = ChatBedrock(
        model_id="anthropic.claude-3-haiku-20240307-v1:0",
        region_name=config.BEDROCK_REGION,
        model_kwargs={"temperature": 0.1}
    )
    
    retriever = get_retriever()
    memory = get_memory(session_id)
    
    chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=retriever,
        memory=memory,
        return_source_documents=True,
        verbose=True
    )
    
    return chain

def generate_response(question: str, session_id: str):
    chain = get_rag_chain(session_id)
    
    response = chain.invoke({"question": question})
    
    # Extract sources for transparency
    sources = []
    for doc in response.get("source_documents", []):
        source_name = doc.metadata.get("source", "Unknown Source")
        sources.append({
            "source": source_name,
            "content": doc.page_content[:200] + "..." # Just a snippet
        })
        
    return {
        "answer": response["answer"],
        "sources": sources
    }
