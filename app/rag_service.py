import os
from langchain.prompts import PromptTemplate
from langchain.schema.runnable import RunnablePassthrough
from langchain.schema.output_parser import StrOutputParser

# --- تغییرات اصلی برای استفاده از Gemini ---
# from langchain_openai import ChatOpenAI, OpenAIEmbeddings # حذف می‌شود
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings # <--- جایگزین می‌شود
from langchain_community.vectorstores.pgvector import PGVector

# اطلاعات اتصال از متغیرهای محیطی خوانده می‌شود
CONNECTION_STRING = os.getenv("DATABASE_URL")
COLLECTION_NAME = "konkur_documents" # این نام باید با نام استفاده شده در ingest_data.py یکی باشد

# ۱. تعریف مدل زبان (LLM) و امبدینگ گوگل
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.1, convert_system_message_to_human=True)
embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")

# ۲. اتصال به Vector Store موجود (که با وکتورهای Gemini پر شده است)
vectorstore = PGVector(
    connection_string=CONNECTION_STRING,
    embedding_function=embeddings,
    collection_name=COLLECTION_NAME,
)
retriever = vectorstore.as_retriever()

# ۳. قالب Prompt برای RAG (بدون تغییر)
template = """
شما یک دستیار هوشمند و متخصص کنکور هستید. فقط بر اساس اطلاعات زمینه‌ای که در اختیار شما قرار گرفته است به سوال پاسخ دهید. پاسخ شما باید دقیق، کامل و روان باشد. اگر پاسخ در اطلاعات زمینه وجود نداشت، بگویید "اطلاعات کافی برای پاسخ به این سوال در پایگاه دانش من وجود ندارد. ولی جواب سوالاتی مثل سوالات کلی برای ارتباط برقرار کردن با کاربر را جواب بده"

اطلاعات زمینه:
{context}

سوال کاربر:
{question}

پاسخ دقیق و کامل شما:
"""
prompt = PromptTemplate.from_template(template)

# ۴. ساخت RAG Chain (بدون تغییر)
rag_chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

def ask_question(question: str) -> str:
    """Invokes the RAG chain with a user's question."""
    return rag_chain.invoke(question)