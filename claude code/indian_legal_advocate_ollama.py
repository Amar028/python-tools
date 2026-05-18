#!/usr/bin/env python
"""
Indian Legal Advocate RAG using LightRAG with Ollama and Chroma DB
Provides legal guidance based on Indian laws and regulations
"""

import os
import requests
import tarfile
import zipfile
from pathlib import Path
from lightrag import LightRAG, QueryParam
from lightrag.llm.ollama import ollama_model_complete
from lightrag.llm.hf import hf_embed
from lightrag.utils import EmbeddingFunc
from lightrag.kg.shared_storage import initialize_pipeline_status

# Configuration for Indian Legal Advocate RAG with Ollama
WORKING_DIR = "./indian_law_knowledge_base_ollama"
DATA_DIR = "./indian_law_data"
OLLAMA_HOST = "http://localhost:11434"  # Default Ollama host

def setup_indian_legal_rag_ollama():
    """Setup LightRAG for Indian legal advice using Ollama"""
    
    # Ensure directories exist
    for directory in [WORKING_DIR, DATA_DIR]:
        if not os.path.exists(directory):
            os.makedirs(directory)
    
    # Initialize LightRAG with Ollama configuration
    rag = LightRAG(
        working_dir=WORKING_DIR,
        llm_model_func=ollama_model_complete,  # Using Ollama for LLM
        llm_model_name="llama3.1:8b",  # You can change this to other models like mistral, codellama, etc.
        llm_model_max_token_size=32768,  # Large context for legal documents
        llm_model_max_async=4,
        llm_model_max_parallel=2,
        # Ollama specific configs
        llm_model_kwargs={"host": OLLAMA_HOST, "options": {"num_ctx": 32768}},
        embedding_func=EmbeddingFunc(
            embedding_dim=768,  # BGE-M3 embedding dimension
            max_token_size=512,
            func=lambda texts: hf_embed(
                texts, 
                tokenizer="BAAI/bge-m3",  # Excellent multilingual embedding model
                embed_model="BAAI/bge-m3"
            )
        ),
    )
    
    return rag

def download_indian_legal_knowledge_base():
    """Download Indian legal knowledge base from internet sources"""
    
    print("Downloading Indian legal knowledge base...")
    
    # Create data directory
    os.makedirs(DATA_DIR, exist_ok=True)
    
    # Define some public domain Indian legal resources to download
    resources = {
        "constitution.txt": "https://raw.githubusercontent.com/kanoop/Indian-Constitution/master/constitution.txt",
        "ipc.txt": "https://raw.githubusercontent.com/kanoop/IPC/master/ipc.txt",
        # Note: These are example URLs - actual sources may vary
        # For a more comprehensive collection, you might want to use:
        # - Indian Kanoon API (requires permission)
        # - Government of India websites
        # - Legal information institutes
    }
    
    # Download each resource
    for filename, url in resources.items():
        filepath = os.path.join(DATA_DIR, filename)
        if not os.path.exists(filepath):
            try:
                print(f"Downloading {filename}...")
                response = requests.get(url, timeout=30)
                response.raise_for_status()
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(response.text)
                print(f"Downloaded {filename}")
            except Exception as e:
                print(f"Failed to download {filename}: {str(e)}")
                # Create a placeholder file with instructions
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(f"# {filename}\n\n")
                    f.write(f"Please manually add content for {filename} from reliable sources.\n")
                    f.write(f"Failed to download from {url}: {str(e)}\n")
        else:
            print(f"{filename} already exists, skipping download.")
    
    # Create additional directory structure for organized legal data
    subdirs = ["constitution", "acts", "court_judgments", "legal_commentaries"]
    for subdir in subdirs:
        subdir_path = os.path.join(DATA_DIR, subdir)
        os.makedirs(subdir_path, exist_ok=True)
        
        # Create README files in each subdirectory
        readme_path = os.path.join(subdir_path, "README.md")
        if not os.path.exists(readme_path):
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write(f"# {subdir.replace('_', ' ').title()}\n\n")
                f.write(f"Add your {subdir.replace('_', ' ')} documents here in .txt or .md format.\n")
    
    print(f"Knowledge base setup complete in {DATA_DIR}")
    print("Please add more comprehensive Indian legal documents to improve the system's accuracy.")

def load_indian_legal_documents(rag, data_directory=None):
    """Load Indian legal documents into the RAG system"""
    
    if data_directory is None:
        data_directory = DATA_DIR
    
    if not os.path.exists(data_directory):
        print(f"Data directory {data_directory} not found. Running download function...")
        download_indian_legal_knowledge_base()
    
    # Supported file extensions
    extensions = ['.txt', '.md', '.pdf', '.docx', '.html']
    
    # Walk through directory and insert documents
    file_count = 0
    for root, dirs, files in os.walk(data_directory):
        for file in files:
            if any(file.lower().endswith(ext) for ext in extensions):
                file_path = os.path.join(root, file)
                try:
                    # Handle different file types
                    if file.lower().endswith('.pdf'):
                        # For PDF files, you might need additional libraries like PyPDF2 or pdfplumber
                        # For simplicity, we'll skip PDF processing in this example
                        # In production, you'd want to extract text from PDFs
                        print(f"Skipping PDF file (text extraction not implemented): {file_path}")
                        continue
                    elif file.lower().endswith('.docx'):
                        # For DOCX files, you'd need python-docx
                        print(f"Skipping DOCX file (text extraction not implemented): {file_path}")
                        continue
                    elif file.lower().endswith('.html'):
                        # For HTML files, you might want to use BeautifulSoup to extract text
                        print(f"Skipping HTML file (text extraction not implemented): {file_path}")
                        continue
                    else:
                        # For text/markdown files
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                    
                    if content.strip():  # Only insert non-empty content
                        rag.insert(content)
                        file_count += 1
                        print(f"Inserted ({file_count}): {file_path}")
                        
                except UnicodeDecodeError:
                    # Try with different encoding
                    try:
                        with open(file_path, 'r', encoding='latin-1', errors='ignore') as f:
                            content = f.read()
                        if content.strip():
                            rag.insert(content)
                            file_count += 1
                            print(f"Inserted ({file_count}) with latin-1: {file_path}")
                    except Exception as e2:
                        print(f"Error processing {file_path} (tried utf-8 and latin-1): {str(e2)}")
                except Exception as e:
                    print(f"Error processing {file_path}: {str(e)}")
    
    print(f"Finished loading {file_count} documents into the knowledge base.")
    return file_count

def get_legal_advice(rag, query, mode="mix"):
    """
    Get legal advice based on Indian law using Ollama
    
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
    )
    
    # Get response from RAG
    try:
        response = rag.query(query, param=param)
        return response
    except Exception as e:
        return f"I apologize, but I encountered an error while processing your legal query: {str(e)}"

def check_ollama_connection():
    """Check if Ollama is running and accessible"""
    try:
        response = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [model["name"] for model in models]
            print(f"Ollama is running. Available models: {model_names}")
            return True
        else:
            print(f"Ollama returned status code: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"Cannot connect to Ollama at {OLLAMA_HOST}: {str(e)}")
        print("Please make sure Ollama is installed and running.")
        print("Installation instructions: https://ollama.com/download")
        print("After installation, run: ollama serve")
        return False

def pull_ollama_model(model_name="llama3.1:8b"):
    """Pull the specified Ollama model if not already available"""
    try:
        # Check if model is already available
        response = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [model["name"] for model in models]
            
            if model_name in model_names:
                print(f"Model {model_name} is already available.")
                return True
        
        # Pull the model
        print(f"Pulling model {model_name}... This may take a while.")
        response = requests.post(
            f"{OLLAMA_HOST}/api/pull",
            json={"name": model_name},
            timeout=300  # 5 minute timeout for pulling
        )
        
        if response.status_code == 200:
            print(f"Successfully pulled model {model_name}")
            return True
        else:
            print(f"Failed to pull model {model_name}. Status code: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"Error pulling model {model_name}: {str(e)}")
        return False

def main():
    """Main function to run the Indian Legal Advocate with Ollama"""
    
    print("=" * 60)
    print("Indian Legal Advocate RAG System (Ollama + Chroma DB)")
    print("=" * 60)
    
    # Check Ollama connection
    if not check_ollama_connection():
        print("\nCannot proceed without Ollama running.")
        print("Please install and start Ollama, then run this script again.")
        return
    
    # Setup RAG system
    print("\nSetting up Indian Legal Advocate RAG...")
    try:
        rag = setup_indian_legal_rag_ollama()
        print("RAG system initialized successfully.")
    except Exception as e:
        print(f"Failed to initialize RAG system: {str(e)}")
        return
    
    # Pull recommended model if needed
    recommended_model = "llama3.1:8b"  # Good balance of capability and size
    print(f"\nChecking for recommended model: {recommended_model}")
    if not pull_ollama_model(recommended_model):
        print("Warning: Could not pull recommended model. Trying to use what's available.")
    
    # Load or download Indian legal documents
    print("\nLoading Indian legal knowledge base...")
    doc_count = load_indian_legal_documents(rag)
    
    if doc_count == 0:
        print("\nWarning: No documents were loaded into the knowledge base.")
        print("The system will have limited legal knowledge.")
        print("Please add Indian legal documents to:", DATA_DIR)
    else:
        print(f"\nKnowledge base loaded with {doc_count} documents.")
    
    print("\n" + "=" * 60)
    print("Indian Legal Advocate is ready!")
    print("Ask your legal questions about Indian law (type 'exit' to quit)")
    print("=" * 60)
    
    # Conversation loop
    conversation_history = []
    
    while True:
        try:
            user_query = input("\nYou: ").strip()
            
            if user_query.lower() in ['exit', 'quit', 'bye', 'q']:
                print("\nAdvocate: Thank you for consulting. ")
                print("Remember: This is AI-generated information and not a substitute for ")
                print("professional legal advice from a qualified advocate.")
                break
            
            if not user_query:
                continue
            
            # Get legal advice
            print("\nAdvocate: ", end="", flush=True)
            advice = get_legal_advice(
                rag, 
                user_query, 
                mode="mix"  # Recommended for legal queries
            )
            
            print(advice)
            
            # Update conversation history (simplified)
            conversation_history.append({"role": "user", "content": user_query})
            conversation_history.append({"role": "assistant", "content": advice})
            
            # Keep history manageable
            if len(conversation_history) > 10:
                conversation_history = conversation_history[-10:]
                
        except KeyboardInterrupt:
            print("\n\nAdvocate: Session interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\nAdvocate: I apologize, but I encountered an error: {str(e)}")
            print("Please try rephrasing your question or check the system logs.")

if __name__ == "__main__":
    # Before running, make sure to:
    # 1. Install Ollama: https://ollama.com/download
    # 2. Start Ollama service: ollama serve
    # 3. Install required packages: pip install lightrag-hku[ollama]
    
    main()