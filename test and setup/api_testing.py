# from langchain_google_genai import ChatGoogleGenerativeAI
import os
from google import genai
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
model=os.getenv("GEMINI_MODEL")



# The client gets the API key from the environment variable `GEMINI_API_KEY`.
client = genai.Client(api_key=api_key)

response = client.models.generate_content(
    model=str(model), contents="Explain how AI works in a few words"
)
print(response.text)
