from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

# STREAMING: mostrar la respuesta a medida que Claude la genera.
# No termina antes, pero la persona empieza a leer enseguida.
#
# Eventos que manda la API:
#   content_block_delta -> un pedacito de texto (el que mas importa)
#   message_delta       -> llega casi al final: stop_reason y usage (NO trae texto)
#   message_stop        -> aviso de que termino

MODEL = "claude-haiku-5-5"

# Haiku 5.5 piensa antes de responder y eso tambien gasta max_tokens.
# Si el limite es muy bajo, puede cortarse antes de escribir texto.
MAX_TOKENS = 2000


def add_user_message(messages, text):
    messages.append({"role": "user", "content": text})


def add_assistant_message(messages, text):
    messages.append({"role": "assistant", "content": text})


def chat_stream(messages):
    # El SDK escucha los eventos y arma el mensaje por nosotros.
    with client.messages.stream(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        messages=messages,
    ) as stream:
        # text_stream da solo los pedacitos de texto: son para la PANTALLA.
        # end="" evita el salto de linea; flush=True lo muestra al instante.
        for text in stream.text_stream:
            print(text, end="", flush=True)
        print()

        # El mensaje completo, ya ensamblado: es para el HISTORIAL.
        final = stream.get_final_message()

    # end_turn = termino solo; max_tokens = se quedo sin espacio.
    print(f"[stop_reason: {final.stop_reason} | output_tokens: {final.usage.output_tokens}]")

    return "".join(b.text for b in final.content if b.type == "text")


messages = []

print("--- Pregunta 1 ---")
add_user_message(messages, "Dame 3 consejos cortos para aprender Python, numerados.")
answer = chat_stream(messages)

# La API no guarda estado: si no agrego la respuesta como assistant,
# Claude no va a saber de que hablo en la pregunta 2.
add_assistant_message(messages, answer)

print("\n--- Pregunta 2 ---")
add_user_message(messages, "Explicame mejor el segundo punto, en dos oraciones.")
answer = chat_stream(messages)
add_assistant_message(messages, answer)
