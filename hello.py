from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()


def add_user_message(messages, text):
    user_message = {"role": "user", "content": text}
    messages.append(user_message)


def add_assistant_message(messages, text):
    assistant_message = {"role": "assistant", "content": text}
    messages.append(assistant_message)


def chat(messages):
    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=200,
        messages=messages,
    )
    return "".join(b.text for b in message.content if b.type == "text")


messages = []
add_user_message(messages, "Define quantum computing in one sentence")

answer = chat(messages)
print("1)", answer)
add_assistant_message(messages, answer)

add_user_message(messages, "Give me another sentence")
answer = chat(messages)
print("2)", answer)