from dotenv import load_dotenv

import os

from  langchain_openai import ChatOpenAI

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser   

from fastapi import FastAPI

from langserve import add_routes

import uvicorn 

load_dotenv()

os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"
os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHAIN_PROJECT"] = "chatbot-project"               



app = FastAPI()

llm = ChatOpenAI(
    model="openai/gpt-oss-20b:free",
    openai_api_key=os.getenv("OPENROUTER_API_KEY"),
    openai_api_base="https://openrouter.ai/api/v1",
    temperature=0.7,
)

prompt = ChatPromptTemplate.from_template("Write a poem about specific topic: {text}")

add_routes(
    app,
    prompt | llm ,
    path="/chat/poem"
) 


if(__name__ == "__main__"):
    uvicorn.run(app, host="", port=8000)