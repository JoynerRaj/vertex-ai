from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document as LCDocument

def chunk_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )
    
    # Standardize all inputs into LangChain Document objects
    lc_docs = []
    for doc in documents:
        if isinstance(doc, dict):
            lc_docs.append(LCDocument(
                page_content=doc.get("page_content", ""),
                metadata=doc.get("metadata", {})
            ))
        else:
            lc_docs.append(doc)
            
    chunks = splitter.split_documents(lc_docs)
    return chunks