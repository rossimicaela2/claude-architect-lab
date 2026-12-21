import json

from dotenv import load_dotenv
from pydantic import BaseModel
import anthropic

load_dotenv()
client = anthropic.Anthropic()

# DATOS ESTRUCTURADOS: que Claude devuelva datos que mi codigo pueda leer,
# sin un "Claro, aca tenes!" adelante ni explicaciones atras.

# Ticket ficticio
TICKET = """
Hola, soy Laura Gomez. Cambie de celular y desde ayer no puedo entrar
a mi cuenta: el codigo de verificacion me llega al numero viejo.
"""


# --- FORMA 1: la del curso (prefill + stop_sequences) ---
# Los modelos Claude 4.6 en adelante rechazan el prefill (error 400),
# por eso aca uso Haiku 4.5.
def extract_with_prefill(ticket):
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=500,
        messages=[
            {
                "role": "user",
                "content": f"Extrae 'nombre' y 'problema' de este ticket, en JSON:\n{ticket}",
            },
            # Prefill: Claude cree que ya abrio el bloque y sigue con los datos.
            # Saca lo que sobra ADELANTE.
            {"role": "assistant", "content": "```json"},
        ],
        # La API corta cuando Claude va a cerrar el bloque.
        # Saca lo que sobra ATRAS.
        stop_sequences=["```"],
    )
    print(f"[stop_reason: {message.stop_reason}]")  # esperado: stop_sequence

    text = "".join(b.text for b in message.content if b.type == "text")
    # Si sobra texto que no es JSON, json.loads tira JSONDecodeError.
    return json.loads(text)


# --- FORMA 2: la actual (structured outputs) ---
# Defino los campos, como un struct Codable en Swift.
class Ticket(BaseModel):
    nombre: str
    problema: str


def extract_with_schema(ticket):
    response = client.messages.parse(
        model="claude-haiku-5-5",
        max_tokens=2000,
        messages=[
            {
                "role": "user",
                "content": f"Extrae el nombre y el problema de este ticket:\n{ticket}",
            }
        ],
        output_format=Ticket,
    )
    print(f"[stop_reason: {response.stop_reason}]")  # esperado: end_turn

    # Si se corto (max_tokens) o Claude se nego, los datos pueden no servir.
    if response.stop_reason != "end_turn":
        raise RuntimeError(f"Respuesta incompleta: {response.stop_reason}")

    # Asegura la FORMA (que esten los campos), no que los datos sean correctos.
    return response.parsed_output


print("--- Forma 1: prefill + stop_sequences ---")
data = extract_with_prefill(TICKET)
print(data["nombre"], "->", data["problema"])

print("\n--- Forma 2: structured outputs ---")
result = extract_with_schema(TICKET)
print(result.nombre, "->", result.problema)
