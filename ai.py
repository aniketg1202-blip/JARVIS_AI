import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def get_api_key():
    # Local computer: read from .env
    api_key = os.getenv("GROQ_API_KEY")

    if api_key:
        return api_key

    # Streamlit Cloud: read from Streamlit Secrets
    try:
        import streamlit as st

        api_key = st.secrets.get("GROQ_API_KEY")

        if api_key:
            return api_key

    except Exception:
        pass

    return None


api_key = get_api_key()

if not api_key:
    raise ValueError(
        "GROQ_API_KEY is not configured. "
        "Add it to .env locally or Streamlit Secrets when deployed."
    )


client = Groq(api_key=api_key)


def ask_ai(question):
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are JARVIS, a helpful AI voice assistant. "
                        "Give clear, concise answers suitable for voice output. "
                        "Address the user as sir when appropriate."
                    ),
                },
                {
                    "role": "user",
                    "content": question,
                },
            ],
            temperature=0.7,
            max_tokens=500,
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Sorry, sir. I could not process that request. {e}"


if __name__ == "__main__":
    print("JARVIS AI Test")
    print("----------------")

    question = input("Ask JARVIS: ")
    answer = ask_ai(question)

    print("\nJARVIS:", answer)