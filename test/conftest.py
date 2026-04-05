import os
import sys
import shutil
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

import pytest
from fastapi.testclient import TestClient
from langchain_core.documents import Document


@pytest.fixture
def tmp_dirs(monkeypatch, tmp_path):
    """Create temporary directories for data and faiss_index, and change to them."""
    data_dir = tmp_path / "data"
    faiss_dir = tmp_path / "faiss_index"
    data_dir.mkdir()
    faiss_dir.mkdir()
    
    # Change working directory to tmp_path so relative paths work
    monkeypatch.chdir(tmp_path)
    
    return {
        "data": data_dir,
        "faiss": faiss_dir,
        "root": tmp_path,
    }


@pytest.fixture
def stub_model_loader(monkeypatch):
    """Mock the model loader to avoid loading actual ML models."""
    
    class StubEmbeddings:
        """Stub embeddings that returns fixed 384-dimensional vectors."""
        def embed_query(self, text: str):
            return [0.1] * 384
        
        def embed_documents(self, texts: list):
            return [[0.1] * 384 for _ in texts]
        
        def __call__(self, text: str):
            """Make it callable for FAISS compatibility."""
            return [0.1] * 384
    
    class StubLLM:
        """Stub LLM that returns a fixed answer."""
        def invoke(self, *args, **kwargs):
            return "stubbed answer"
        
        def __call__(self, *args, **kwargs):
            return "stubbed answer"
    
    class StubModelLoader:
        def __init__(self):
            pass
        
        def load_embeddings(self):
            return StubEmbeddings()
        
        def load_llm(self):
            return StubLLM()
    
    monkeypatch.setattr(
        "multi_doc_chat.utils.model_loader.ModelLoader",
        StubModelLoader
    )
    monkeypatch.setattr(
        "multi_doc_chat.src.data_ingestion.data_ingestion.ModelLoader",
        StubModelLoader
    )
    monkeypatch.setattr(
        "multi_doc_chat.src.document_chat.retrieval.ModelLoader",
        StubModelLoader
    )
    
    return {
        "embeddings": StubEmbeddings(),
        "llm": StubLLM(),
    }


@pytest.fixture
def stub_rag(monkeypatch, stub_model_loader):
    """Mock ConversationalRAG to return a stubbed answer."""
    class StubRAG:
        def __init__(self, session_id=None):
            self.session_id = session_id
            self.conversation_history = []
        
        def load_retriever_from_faiss(self, index_path, *args, **kwargs):
            pass
        
        def invoke(self, query, chat_history=None, *args, **kwargs):
            if chat_history:
                self.conversation_history.extend(chat_history)
            self.conversation_history.append({"role": "user", "content": query})
            self.conversation_history.append({"role": "assistant", "content": "stubbed answer"})
            return "stubbed answer"
    
    monkeypatch.setattr(
        "main.ConversationalRAG",
        StubRAG
    )
    monkeypatch.setattr(
        "multi_doc_chat.src.document_chat.retrieval.ConversationalRAG",
        StubRAG
    )


@pytest.fixture
def stub_ingestor(monkeypatch, stub_model_loader):
    """Mock ChatIngestor to avoid actual file ingestion."""
    class StubIngestor:
        def __init__(self, temp_base=None, faiss_base=None, use_session_dirs=True):
            self.session_id = "stub_session_123"
            self.temp_base = Path(temp_base) if temp_base else Path("data")
            self.faiss_base = Path(faiss_base) if faiss_base else Path("faiss_index")
            self.use_session_dirs = use_session_dirs
            if use_session_dirs:
                self.temp_dir = self.temp_base / self.session_id
                self.faiss_dir = self.faiss_base / self.session_id
            else:
                self.temp_dir = self.temp_base
                self.faiss_dir = self.faiss_base
        
        def built_retriver(self, *args, **kwargs):
            # Create directories if they don't exist
            self.temp_dir.mkdir(parents=True, exist_ok=True)
            self.faiss_dir.mkdir(parents=True, exist_ok=True)
            return Mock(invoke=Mock(return_value="stubbed answer"))
        
        def ingest_and_build_retriever(self, files):
            # Create directories if they don't exist
            self.temp_dir.mkdir(parents=True, exist_ok=True)
            self.faiss_dir.mkdir(parents=True, exist_ok=True)
            return Mock(invoke=Mock(return_value="stubbed answer"))
    
    monkeypatch.setattr(
        "main.ChatIngestor",
        StubIngestor
    )
    monkeypatch.setattr(
        "multi_doc_chat.src.data_ingestion.data_ingestion.ChatIngestor",
        StubIngestor
    )


@pytest.fixture
def clear_sessions(monkeypatch):
    """Clear the SESSIONS dict before and after each test."""
    import main
    main.SESSIONS.clear()
    yield
    main.SESSIONS.clear()


@pytest.fixture
def client(clear_sessions):
    """Create a TestClient for the FastAPI app."""
    import main
    return TestClient(main.app)
