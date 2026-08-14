import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY was not found in .env")

client = Groq(api_key=api_key)


def ask_ai(question):
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",

            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are JARVIS, a personal voice assistant. "
                        "Answer naturally and briefly. "
                        "Keep normal answers to 1-3 short sentences. "
                        "Do not use markdown, bullet points, or long explanations "
                        "unless the user specifically asks for details. "
                        "Speak like a helpful futuristic assistant."
                    )
                },
                {
                    "role": "user",
                    "content": question
                }
            ],

            temperature=0.5,
            max_tokens=50
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"Sorry sir, I could not connect to my AI brain."


if __name__ == "__main__":
    print("JARVIS AI Test")
    print("----------------")

    question = input("Ask JARVIS: ")
    answer = ask_ai(question)

    print("\nJARVIS:", answer)