from langchain_groq import ChatGroq
import os


os.environ["GROQ_API_KEY"] = "gsk_***************************************"


llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0
)