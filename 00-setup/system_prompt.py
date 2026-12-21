from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()


def add_user_message(messages, text):
    messages.append({"role": "user", "content": text})


def add_assistant_message(messages, text):
    messages.append({"role": "assistant", "content": text})


def chat(messages, system=None):
    params = {
        "model": "claude-haiku-5-5",
        "max_tokens": 2000,
        "messages": messages,
    }
    if system:
        params["system"] = system

    message = client.messages.create(**params)
    return "".join(b.text for b in message.content if b.type == "text")


system = """
You are a patient math tutor.
Do not directly answer a student's questions.
Guide them to a solution step by step.
"""

messages = []
add_user_message(messages, "How do I solve 5x + 3 = 2 for x?")
answer = chat(messages, system=system)
print(answer)
