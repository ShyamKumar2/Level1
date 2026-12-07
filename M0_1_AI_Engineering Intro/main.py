from dotenv import load_dotenv
import os
import anthropic

load_dotenv()
key = os.getenv("ANTHROPIC_API_KEY")

client = anthropic.Anthropic(api_key=key)

msg = client.messages.create(
    model="claude-haiku-4-5",
    max_tokens=100,
    messages=[{"role": "user", "content": "Say hello in one line"}],
)
print(msg.content[0].text)