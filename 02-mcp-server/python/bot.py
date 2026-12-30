"""Bot de soporte de cuentas: un cliente MCP + Claude en un loop de agente.

    python bot.py

Comandos dentro del chat:
    @ACC-1002            agrega la ficha de esa cuenta al mensaje (resource)
    /diagnosticar <txt>  usa el prompt "diagnosticar_ticket" del servidor
    salir                termina
"""

import asyncio
import json
import os
import re
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
MODEL = os.getenv("CLAUDE_MODEL", "claude-haiku-5-5")
MAX_PASOS = 10  # guardrail: tope de vueltas del loop para no quedar girando
SERVER = Path(__file__).with_name("server.py")


def tools_para_claude(tools_mcp) -> list[dict]:
    """Traduce las tools de MCP al formato de tools de la API de Claude.
    Es casi un copiar y pegar: MCP ya trae nombre, descripcion y JSON schema."""
    return [
        {"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
        for t in tools_mcp
    ]


def es_destructiva(tool) -> bool:
    return bool(tool.annotations and tool.annotations.destructive_hint)


def texto_de(bloques) -> str:
    return "\n".join(b.text for b in bloques if getattr(b, "text", None))


async def agregar_menciones(session: ClientSession, mensaje: str) -> str:
    """@ACC-1002 -> lee el resource cuentas://ACC-1002 y lo suma como contexto.
    La APP decide leer el resource; Claude no tiene que gastar una tool call."""
    extras = []
    for cuenta_id in re.findall(r"@(ACC-\d+)", mensaje, flags=re.IGNORECASE):
        try:
            r = await session.read_resource(f"cuentas://{cuenta_id.upper()}")
            extras.append(f'<cuenta id="{cuenta_id.upper()}">\n{r.contents[0].text}\n</cuenta>')
        except Exception as e:  # cuenta inexistente: se lo aviso a Claude
            extras.append(f"<error>{e}</error>")
    return mensaje + ("\n\n" + "\n".join(extras) if extras else "")


async def turno_del_agente(session, claude, tools_mcp, system, mensajes):
    """El loop del agente: Claude pide tools hasta que responde con texto."""
    por_nombre = {t.name: t for t in tools_mcp}
    for _ in range(MAX_PASOS):
        respuesta = claude.messages.create(
            model=MODEL,
            max_tokens=4000,  # el modelo puede pensar antes de responder y eso tambien consume tokens
            system=system,
            tools=tools_para_claude(tools_mcp),
            messages=mensajes,
        )
        mensajes.append({"role": "assistant", "content": respuesta.content})

        if respuesta.stop_reason != "tool_use":
            print(f"\n🤖 {texto_de(respuesta.content)}\n")
            return

        resultados = []
        for bloque in respuesta.content:
            if bloque.type != "tool_use":
                continue
            args = json.dumps(bloque.input, ensure_ascii=False)
            print(f"   🔧 {bloque.name}({args})")

            # Humano en el circuito: las tools destructivas necesitan un "s".
            tool = por_nombre.get(bloque.name)
            if tool and es_destructiva(tool):
                ok = input(f"   ⚠️  {bloque.name} es destructiva. ¿La ejecuto? [s/N] ").strip().lower()
                if ok != "s":
                    resultados.append({
                        "type": "tool_result", "tool_use_id": bloque.id, "is_error": True,
                        "content": "El operador humano NO autorizo esta accion. Proponé otra salida.",
                    })
                    continue

            r = await session.call_tool(bloque.name, bloque.input)
            contenido = texto_de(r.content)
            vista = " ".join(contenido.split())[:100]
            print(f"   {'❌' if r.is_error else '✅'} {vista}")
            resultados.append({
                "type": "tool_result", "tool_use_id": bloque.id,
                "content": contenido, "is_error": bool(r.is_error),
            })

        mensajes.append({"role": "user", "content": resultados})

    print(f"\n🤖 Llegue al tope de {MAX_PASOS} pasos sin terminar. Escalalo a un humano.\n")


async def main():
    claude = anthropic.Anthropic()
    servidor = StdioServerParameters(command=sys.executable, args=[str(SERVER)])

    # El bot LANZA el servidor como un proceso aparte y le habla por stdio.
    async with stdio_client(servidor) as (leer, escribir):
        async with ClientSession(leer, escribir) as session:
            await session.initialize()
            tools_mcp = (await session.list_tools()).tools

            # Resource elegido por la app: la politica va al system prompt.
            politica = (await session.read_resource("politicas://recuperacion")).contents[0].text
            system = (
                "Sos el agente de soporte de cuentas de una app ficticia. Respondé en español, "
                "breve y claro. Usá las tools para investigar antes de concluir y respetá "
                f"SIEMPRE esta politica:\n<politica>\n{politica}\n</politica>"
            )

            print(f"Bot de soporte ({MODEL}) con {len(tools_mcp)} tools: "
                  + ", ".join(t.name for t in tools_mcp))
            print("Probá: no puedo entrar, soy martin.sosa@ejemplo.com  |  @ACC-1001  |  /diagnosticar <ticket>\n")

            mensajes = []
            while True:
                try:
                    entrada = input("Vos: ").strip()
                except (EOFError, KeyboardInterrupt):
                    break
                if not entrada:
                    continue
                if entrada.lower() in {"salir", "exit"}:
                    break

                if entrada.startswith("/diagnosticar "):
                    # Prompt elegido por el usuario: el servidor arma el mensaje.
                    p = await session.get_prompt("diagnosticar_ticket", {"ticket": entrada[14:]})
                    entrada = p.messages[0].content.text

                entrada = await agregar_menciones(session, entrada)
                mensajes.append({"role": "user", "content": entrada})
                await turno_del_agente(session, claude, tools_mcp, system, mensajes)


if __name__ == "__main__":
    asyncio.run(main())
