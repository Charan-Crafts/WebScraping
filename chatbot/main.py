from dotenv import load_dotenv
import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import streamlit as st

load_dotenv()

os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"
os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHAIN_PROJECT"] = "chatbot-project"  

# Initialize ChatOpenAI with OpenRouter
llm = ChatOpenAI(
    model="openai/gpt-oss-20b:free",
    openai_api_key=os.getenv("OPENROUTER_API_KEY"),
    openai_api_base="https://openrouter.ai/api/v1",
    temperature=0.7,
)

# Create prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant."),
    ("user", "{text}")
])

# Create chain
chain = prompt | llm | StrOutputParser()

st.title("💬 Chat with OpenRouter + LangChain")

input_text = st.text_input("Enter your question:")

if input_text:
    with st.spinner("Thinking..."):
        try:
            response = chain.invoke({"text": input_text})
            st.write("**Answer:**")
            st.write(response)
        except Exception as e:
            st.error(f"Error: {str(e)}")