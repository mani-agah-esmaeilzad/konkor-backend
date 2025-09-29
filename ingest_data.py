import os
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from dotenv import load_dotenv

from app import models
from app.database import Base
# مطمئن شوید که فایل my_data.py در کنار این اسکریپت قرار دارد
from my_data import KONKUR_1402_TAJROBI 

from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

def main():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise ValueError("DATABASE_URL not found in .env file")
    
    engine = create_engine(db_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()

    print("Creating database tables if they don't exist...")
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully.")

    try:
        # (کد مربوط به پر کردن جداول questions, options و ... بدون تغییر باقی می‌ماند)
        
        # --- مرحله ۲: ایجاد وکتور با نام ستون اصلاح شده ---
        print("\n--- Step 2: Creating embeddings with Google Gemini model ---")
        
        embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
        
        questions_from_db = db.query(models.Question).all()

        print("Clearing old embeddings...")
        db.query(models.KnowledgeChunk).delete()
        db.commit()

        for question in questions_from_db:
            content_to_embed = f"سوال: {question.question_text}\nتوضیح کامل: {question.explanation}"
            
            # ساخت دیکشنری فراداده
            metadata_dict = {
                "question_id": question.id,
                "source": question.source,
                "subject": question.topic.subject.name if question.topic and question.topic.subject else "N/A",
                "topic": question.topic.name if question.topic else "N/A",
                "difficulty": question.difficulty
            }

            embedding_vector = embeddings.embed_query(content_to_embed)

            # --- تغییر اصلی اینجا اعمال شد ---
            chunk = models.KnowledgeChunk(
                content=content_to_embed,
                chunk_metadata=metadata_dict, # از نام جدید استفاده می‌کنیم
                embedding=embedding_vector
            )
            db.add(chunk)
            print(f"  > Created and stored Gemini embedding for Question ID: {question.id}")
        
        db.commit()
        print("\nRAG knowledge base has been successfully populated with Gemini embeddings!")

    finally:
        db.close()

if __name__ == "__main__":
    main()