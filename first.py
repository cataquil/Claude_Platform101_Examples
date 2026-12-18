from pathlib import Path
from dotenv import load_dotenv
import anthropic

load_dotenv(Path(__file__).parent / "first.env.local", override=True)

client = anthropic.Anthropic()  # picks up the key loaded above
msg = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=200,
    messages=[{"role": "user", "content": "Hello"}],
)
print(msg.content[0].text)