from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from config import get_embeddings

def build_vector_store(documents: list[Document]) -> FAISS:
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=2000,
        chunk_overlap=200,
        length_function=len,
        separators=["\nclass ", "\ndef ", "\n\n", "\n", " ", ""]
    )
    chunks = text_splitter.split_documents(documents)
    if not chunks:
        raise ValueError("No content found in repository to analyze.")
    embeddings = get_embeddings()
    return FAISS.from_documents(chunks, embeddings)

def get_retriever(vector_store: FAISS, k: int = 10):
    return vector_store.as_retriever(search_type="similarity", search_kwargs={"k": k})
