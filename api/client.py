import streamlit as st
import requests

def get_response_from_api(input_text: str):
    payload = {
        "input": {
            "text": input_text
        }
    }

    response = requests.post(
        "http://localhost:8000/chat/poem/invoke",
        json=payload
    )

    print(response.json())  # debug

    return response.json()["output"]

st.title("Poem Generator")

input_text= st.text_input("Enter a topic for the poem:")

if input_text:
    output = get_response_from_api(input_text)
   
    st.write(output)
