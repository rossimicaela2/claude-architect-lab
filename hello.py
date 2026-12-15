from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

resp = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=200,
    messages=[{"role": "user", "content": "Hola! Explicame en 2 líneas qué es un token."}],
)

print(resp.content[0].text)
print("stop_reason:", resp.stop_reason)
print("tokens:", resp.usage.input_tokens, "in /", resp.usage.output_tokens, "out")