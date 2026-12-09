
import os

from dotenv import load_dotenv
from huggingface_hub import InferenceClient

load_dotenv()

client = InferenceClient(
    provider="auto",
    api_key=os.environ["HF_TOKEN"],
    timeout=60
)

response = client.chat_completion(
    model=os.environ["LLM_MODEL"],
    messages=[
        {
            "role": "user",
            "content": "Reply with only: Connection successful"
        }
    ],
    max_tokens=100,
    temperature=0
)

print(response.choices[0].message.content)
