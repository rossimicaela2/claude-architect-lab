from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

# Haiku 4.5 accepts temperature (0 to 1). For Haiku 5.5 the docs say to omit it.
MODEL = "claude-haiku-4-5-20251001"


def add_user_message(messages, text):
    messages.append({"role": "user", "content": text})


def chat(messages, system=None, temperature=None):
    params = {
        "model": MODEL,
        "max_tokens": 200,
        "messages": messages,
    }
    if system:
        params["system"] = system
    # 0 is a valid temperature, but Python treats it as false
    if temperature is not None:
        params["temperature"] = temperature

    message = client.messages.create(**params)
    return "".join(b.text for b in message.content if b.type == "text")


for temperature in (0, 1):
    print(f"\n--- temperature = {temperature} ---")
    for _ in range(3):
        messages = []
        add_user_message(messages, "Give me a movie idea in one sentence.")
        print("-", chat(messages, temperature=temperature))
