# Indian Legal Advocate RAG System

An AI-powered legal assistant for Indian law using LightRAG, Ollama, and Chroma DB.

## Overview

This system provides general legal information about Indian laws and regulations using Retrieval-Augmented Generation (RAG) technology. It combines:

- **LightRAG**: Advanced RAG framework with knowledge graph capabilities
- **Ollama**: Local LLM inference (supports Llama 3, Mistral, etc.)
- **Chroma DB**: Vector database for efficient similarity search
- **BAAI/bge-m3**: Multilingual embedding model excellent for legal text

## ⚠️ IMPORTANT DISCLAIMER

**THIS IS NOT A SUBSTITUTE FOR PROFESSIONAL LEGAL ADVICE.**

Please read the full disclaimer in [LEGAL_DISCLAIMER.md](LEGAL_DISCLAIMER.md) before using this system.

## Features

- Processes Indian legal documents (Constitution, Acts, judgments, etc.)
- Uses local LLMs via Ollama (no API keys needed)
- Efficient vector search with Chroma DB
- Knowledge graph-enhanced retrieval for better legal reasoning
- Multilingual support via BGE-M3 embeddings
- Interactive chat interface
- Configurable query modes (local, global, hybrid, mix)

## Installation

### 1. Prerequisites

- **Ollama**: Install from https://ollama.com/download
  - After installation, start the service: `ollama serve`
- **Python 3.8+**
- **Git** (to clone the repository if needed)

### 2. Setup

```bash
# Clone this repository (if you haven't already)
# git clone <repository-url>
# cd <repository-directory>

# Create and activate virtual environment
python -m venv indian_legal_venv
indian_legal_venv\Scripts\activate  # Windows
# source indian_legal_venv/bin/activate  # Linux/macOS

# Install requirements
pip install -r requirements_indian_legal_ollama.txt

# Verify installation
python -c "import lightrag; print('LightRAG installed successfully')"
```

### 3. First Run

```bash
python indian_legal_advocate_ollama.py
```

The system will:
1. Check if Ollama is running
2. Download a basic Indian legal knowledge base
3. Load documents into the vector database
4. Start an interactive chat session

## Usage

### Interactive Mode

Run the main script:
```bash
python indian_legal_advocate_ollama.py
```

Then ask legal questions like:
- "What is the punishment for murder under IPC Section 302?"
- "Explain fundamental rights under the Indian Constitution"
- "What are the requirements for a valid contract under Indian Contract Act?"
- "How does bail work in CrPC?"

Type `exit`, `quit`, or `bye` to end the session.

### Adding Your Own Legal Documents

1. Place your Indian legal documents (.txt, .md) in the `./indian_law_data/` directory
2. Organize them in subdirectories if desired:
   ```
   indian_law_data/
   ├── constitution/
   ├── acts/
   ├── court_judgments/
   └── legal_commentaries/
   ```
3. Restart the system or use the document loading function to index new documents

## Configuration

### Model Selection

Edit `indian_legal_advocate_ollama.py` to change the Ollama model:
```python
llm_model_name="llama3.1:8b"  # Change to your preferred model
```

Popular models for legal tasks:
- `llama3.1:8b` - Good balance of capability and speed
- `llama3.1:70b` - Highest capability (requires more RAM/VRAM)
- `mistral:7b` - Efficient and capable
- `codellama:7b` - Good for technical legal texts
- `phi3:medium` - Microsoft's capable small model

### Embedding Model

The system uses BAAI/bge-m3 by default, which excels at multilingual legal text.
To change it, modify the `embedding_func` parameter in `setup_indian_legal_rag_ollama()`.

### Query Modes

- `"local"`: Best for specific fact-based questions
- `"global"`: Best for broad legal principles
- `"hybrid"`: Combines local and global
- `"mix"` (default): Uses reranker for optimal results (recommended)

## Knowledge Base Sources

The initial setup downloads basic Indian legal resources. For a comprehensive system, consider adding:

1. **Primary Sources**:
   - Constitution of India
   - Indian Penal Code (IPC)
   - Code of Criminal Procedure (CrPC)
   - Code of Civil Procedure (CPC)
   - Indian Evidence Act
   - Indian Contract Act
   - Specific Relief Act
   - And other central and state acts

2. **Secondary Sources**:
   - Supreme Court judgments
   - High Court rulings
   - Legal commentaries (Mulla, Ratanlal & Dhirajlal, etc.)
   - Law commission reports
   - Legal textbooks

3. **Sources for Documents**:
   - Government of India websites (indiacode.nic.in)
   - Supreme Court website (supremecourtofindia.nic.in)
   - High Court websites
   - Legal information institutes (with proper permissions)
   - Public domain legal repositories

## Performance Tips

1. **Hardware**: 
   - Minimum: 8GB RAM for 7B parameter models
   - Recommended: 16GB+ RAM for better performance
   - GPU acceleration significantly improves speed if available

2. **Model Quantization**: 
   Ollama automatically uses quantized versions for efficiency

3. **Context Window**: 
   The system is configured for 32K token context, suitable for lengthy legal documents

4. **Batch Processing**: 
   For large document sets, consider preprocessing and batch insertion

## Maintenance

### Updating Models

```bash
# Pull a new model
ollama pull llama3.1:8b

# List available models
ollama list

# Remove a model
ollama rm llama3.1:8b
```

### Backing Up Knowledge Base

The knowledge base is stored in:
- `./indian_law_knowledge_base_ollama/` (LightRAG working directory)
- `./indian_law_data/` (Your source documents)

Regularly back up these directories.

## Troubleshooting

### Common Issues

1. **Ollama Connection Errors**:
   - Ensure Ollama is running: `ollama serve`
   - Check if the port is accessible (default 11434)
   - Verify firewall settings

2. **Model Loading Errors**:
   - Verify the model name is correct
   - Ensure sufficient RAM/VRAM is available
   - Try a smaller model if needed

3. **Document Processing Issues**:
   - Check file encodings (use UTF-8 where possible)
   - Large PDFs/DOCX need text extraction preprocessing
   - Special characters may cause issues

4. **Memory Issues**:
   - Reduce `llm_model_max_token_size` if encountering memory errors
   - Close other applications to free RAM
   - Consider using a smaller model

## Extending the System

### Adding Reranker Support

For improved accuracy, uncomment and configure reranker in the setup function:
```python
# Add reranker configuration (requires additional setup)
```

### Multi-modal Support

Integrate with RAG-Anything for processing PDFs, images, and scanned documents:
- See LightRAG documentation for RAG-Anything integration

### API Deployment

Convert to a REST API using FastAPI:
- See LightRAG server documentation
- Deploy with Docker for production use

## Legal Research Best Practices

When using this system for legal research:

1. **Cross-reference**: Always verify information with primary sources
2. **Check Timeliness**: Laws change - verify against latest amendments
3. **Jurisdiction Matters**: Central vs. state laws, specific court jurisdictions
4. **Precedent Value**: Understand binding vs. persuasive precedent
5. **Professional Consultation**: For matters affecting rights/obligations, consult advocates

## Contributing

Contributions to improve the Indian legal knowledge base or system functionality are welcome. Please ensure:
- All added content respects copyright laws
- Proper attribution is given to sources
- Content is verified for accuracy
- Disclaimers are maintained

## Acknowledgments

- LightRAG team for the advanced RAG framework
- Ollama team for making local LLM access accessible
- BAAI for the excellent bge-m3 embedding model
- Chroma DB team for the vector database
- Open legal information initiatives worldwide

---

**Final Reminder**: This system is designed to assist with general legal research and information gathering. For actual legal advice, representation, or matters that could affect your legal rights or obligations, please consult with a qualified advocate licensed to practice law in the relevant jurisdiction in India.

*"Ignorantia juris non excusat" (Ignorance of the law excuses not)* - Legal Principle