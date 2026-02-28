import requests
import os
from dotenv import load_dotenv

load_dotenv()

def call_llm(prompt, system_prompt="You are a helpful assistant.", temperature=0.7):
    api_key = os.getenv("OPENROUTER_API_KEY")

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt}
    ]

    print("Sending request...")
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        timeout=30,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": "meta-llama/llama-3.3-70b-instruct",
            "messages": messages,
            "temperature": temperature
        }
    )
    
    return response.json()["choices"][0]["message"]["content"]