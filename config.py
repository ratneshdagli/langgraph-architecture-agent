from langchain_ollama import ChatOllama
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings

def get_llm(provider: str, model: str, api_key: str = None, temperature: float = 0.2):
    if provider == "ollama":
        return ChatOllama(model=model, temperature=temperature, num_ctx=8192)
    elif provider == "groq":
        if not api_key:
            raise ValueError("Groq API key is required!")
        return ChatGroq(model=model, api_key=api_key, temperature=temperature, max_tokens=4096)
    else:
        raise ValueError(f"Unsupported provider: {provider}")

def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
