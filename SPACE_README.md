# MultiDocChat - HuggingFace Space Deployment

This is a RAG (Retrieval-Augmented Generation) application deployed on HuggingFace Spaces.

## Features
- Upload multiple documents (PDF, TXT, DOCX)
- Chat with your documents using AI
- Session-based conversation management
- Vector embeddings with FAISS

## Required Environment Variables

Set these in your HuggingFace Space settings:

- **OPENAI_API_KEY**: Your OpenAI API key (for GPT models and embeddings)

## How to Use

1. Upload one or more documents
2. Start asking questions about the uploaded documents
3. The AI will retrieve relevant content and provide answers

## Technology Stack
- FastAPI
- LangChain
- FAISS
- Sentence Transformers
- OpenAI API

## Local Testing
```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Visit `http://localhost:8000` in your browser.
