#!/usr/bin/env python
"""
Indian Legal Advocate RAG using LightRAG
Provides legal guidance based on Indian laws and regulations
"""

import os
from lightrag import LightRAG, QueryParam
from lightrag.llm.openai import openai_complete_if_cache
from lightrag.llm.hf import hf_embed
from lightrag.utils import EmbeddingFunc

# Configuration for Indian Legal Advocate RAG
WORKING_DIR = "./indian_law_knowledge_base"

def setup_indian_legal_rag():
    """Setup LightRAG for Indian legal advice"""
    
    # Ensure working directory exists
    if not os.path.exists(WORKING_DIR):
        os.mkdir(WORKING_DIR)
    
    # Initialize LightRAG with configuration suitable for legal text
    rag = LightRAG(
        working_dir=WORKING_DIR,
        llm_model_func=openai_complete_if_cache,  # Using OpenAI for LLM
        llm_model_name="gpt-4-turbo-preview",  # or gpt-3.5-turbo for cost efficiency
        llm_model_max_token_size=32768,  # Large context for legal documents
        llm_model_max_async=4,
        llm_model_max_parallel=2,
        embedding_func=EmbeddingFunc(
            embedding_dim=768,  # Adjust based on your embedding model
            max_token_size=512,
            func=lambda texts: hf_embed(
                texts, 
                tokenizer="BAAI/bge-m3",  # Excellent multilingual embedding model
                embed_model="BAAI/bge-m3"
            )
        ),
    )
    
    return rag

def load_indian_legal_documents(rag, data_directory="./indian_law_data"):
    """Load Indian legal documents into the RAG system"""
    
    if not os.path.exists(data_directory):
        print(f"Data directory {data_directory} not found. Please prepare your Indian legal documents first.")
        return
    
    # Supported file extensions
    extensions = ['.txt', '.md', '.pdf', '.docx']
    
    # Walk through directory and insert documents
    for root, dirs, files in os.walk(data_directory):
        for file in files:
            if any(file.endswith(ext) for ext in extensions):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    rag.insert(content)
                    print(f"Inserted: {file_path}")
                except Exception as e:
                    print(f"Error processing {file_path}: {str(e)}")

def get_legal_advice(rag, query, mode="mix"):
    """
    Get legal advice based on Indian law
    
    Modes:
    - "local": Focuses on specific entities/relations in the query
    - "global": Focuses on overall knowledge from the entire dataset
    - "hybrid": Combines local and global
    - "mix": Uses reranker for best results (recommended for legal queries)
    """
    
    # Configure query parameters for legal advice
    param = QueryParam(
        mode=mode,
        top_k=10,  # Retrieve more context for legal accuracy
        max_token_for_text_context=4000,  # Allow substantial context
        max_token_for_query_context=2000,
        history_turns=3,  # Remember previous conversation turns
        conversation_history=[],  # Will be populated in actual use
    )
    
    # Get response from RAG
    response = rag.query(query, param=param)
    return response

def main():
    """Main function to run the Indian Legal Advocate"""
    
    print("Initializing Indian Legal Advocate RAG...")
    
    # Setup RAG system
    rag = setup_indian_legal_rag()
    
    # Load Indian legal documents (uncomment and set your data directory)
    # load_indian_legal_documents(rag, "./indian_law_data")
    
    print("Indian Legal Advocate is ready!")
    print("Ask your legal questions (type 'exit' to quit)")
    print("-" * 50)
    
    # Conversation loop
    conversation_history = []
    
    while True:
        user_query = input("\nYou: ").strip()
        
        if user_query.lower() in ['exit', 'quit', 'bye']:
            print("Advocate: Thank you for consulting. Remember, this is AI-generated advice and not a substitute for professional legal counsel.")
            break
        
        if not user_query:
            continue
        
        try:
            # Get legal advice
            advice = get_legal_advice(
                rag, 
                user_query, 
                mode="mix"  # Recommended for legal queries
            )
            
            print(f"\nAdvocate: {advice}")
            
            # Update conversation history (simplified)
            conversation_history.append({"role": "user", "content": user_query})
            conversation_history.append({"role": "assistant", "content": advice})
            
            # Keep history manageable
            if len(conversation_history) > 10:
                conversation_history = conversation_history[-10:]
                
        except Exception as e:
            print(f"\nAdvocate: I apologize, but I encountered an error: {str(e)}")
            print("Please try rephrasing your question or check the system logs.")

if __name__ == "__main__":
    # Before running, make sure to:
    # 1. Set your OPENAI_API_KEY environment variable
    # 2. Prepare your Indian legal documents in ./indian_law_data/
    # 3. Install required packages: pip install lightrag-hku[openai]
    
    main()