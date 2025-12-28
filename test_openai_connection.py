
import os
from dotenv import load_dotenv
import openai


load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
if api_key:
    api_key = api_key.strip()
print(f"API Key loaded. Length: {len(api_key)}")
print(f"Start: {api_key[:5]}, End: {api_key[-5:]}")


try:
    client = openai.OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": "Hello"}]
    )
    print("Success! Response:", response.choices[0].message.content)
except Exception as e:
    print("Error:", e)
