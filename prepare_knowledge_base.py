import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores.pgvector import PGVector
from sqlalchemy import create_engine
from app.models import Base 
from dotenv import load_dotenv

load_dotenv()

PDF_FILE_PATH = "path/to/your/konkur_book.pdf"
COLLECTION_NAME = "konkur_documents"

def main():
    print("Starting knowledge base preparation...")

    db_url = os.getenv("DATABASE_URL")
    engine = create_engine(db_url)
    Base.metadata.create_all(bind=engine)
    print("Database table checked/created.")

    loader = PyPDFLoader(PDF_FILE_PATH)
    documents = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    docs = text_splitter.split_documents(documents)
    print(f"Loaded and split {len(docs)} document chunks.")

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    
    print("Creating embeddings and storing in the database. This may take a while...")
    PGVector.from_documents(
        embedding=embeddings,
        documents=docs,
        collection_name=COLLECTION_NAME,
        connection_string=db_url,
    )

    print("Knowledge base preparation is complete!")

if __name__ == "__main__":
    main()