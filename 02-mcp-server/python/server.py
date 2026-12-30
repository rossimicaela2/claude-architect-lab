"""Servidor MCP "soporte-cuentas".

Expone las tres piezas de MCP sobre cuentas FICTICIAS:
  - Tools:     acciones que Claude decide usar (buscar, listar, cerrar sesion...).
  - Resources: datos que la APP elige leer (la politica, una cuenta).
  - Prompts:   plantillas que el USUARIO elige usar (diagnosticar un ticket).

Nota: en el curso esta clase se llama FastMCP. En la version 2 del SDK de
Python se renombro a MCPServer; la forma de usarla es la misma.
"""

import json
from typing import Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ResourceError, ToolError
from mcp.types import ToolAnnotations

from datos import CUENTAS, POLITICA_RECUPERACION

mcp = MCPServer(
    name="soporte-cuentas",
    instructions="Herramientas de soporte para cuentas ficticias. Antes de actuar, leer la politica.",
)

# Lleva la cuenta de codigos reenviados para respetar la regla 4 de la politica.
_codigos_reenviados: set[str] = set()


def _cuenta(cuenta_id: str) -> dict:
    """Devuelve la cuenta o tira un error claro que Claude pueda leer."""
    cuenta = CUENTAS.get(cuenta_id.strip().upper())
    if cuenta is None:
        # ToolError vuelve a Claude como tool_result con is_error y ESTE mensaje,
        # asi puede corregirse (por ejemplo, buscar primero por email).
        # Cualquier otra excepcion llega como un error generico, sin detalles:
        # el SDK no filtra informacion interna si el codigo explota.
        raise ToolError(f"No existe la cuenta {cuenta_id}. Usa buscar_cuenta con el email.")
    return cuenta


# ---------------------------------------------------------------- TOOLS
# El docstring es la descripcion que lee Claude para decidir cuando usarla:
# es prompt engineering, conviene que diga QUE hace y CUANDO usarla.
# Las anotaciones (read_only, destructive) son pistas para el cliente;
# el bot las usa para pedir confirmacion antes de una accion destructiva.


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def buscar_cuenta(email: str) -> dict:
    """Busca una cuenta por email. Usala primero cuando el usuario da su email
    y todavia no conoces el id de la cuenta. Devuelve id, estado, metodo de 2FA
    e intentos fallidos (sin sesiones)."""
    for cuenta in CUENTAS.values():
        if cuenta["email"].lower() == email.strip().lower():
            return {k: v for k, v in cuenta.items() if k != "sesiones"}
    raise ToolError(f"No hay ninguna cuenta con el email {email}.")


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def listar_sesiones(cuenta_id: str) -> dict:
    """Lista las sesiones abiertas de una cuenta (dispositivo, ciudad, ultima
    actividad). Usala para revisar accesos sospechosos."""
    cuenta = _cuenta(cuenta_id)
    return {"cuenta_id": cuenta["id"], "sesiones": cuenta["sesiones"]}


@mcp.tool(annotations=ToolAnnotations(destructive_hint=True, idempotent_hint=True))
def cerrar_sesion(cuenta_id: str, sesion_id: str) -> str:
    """Cierra una sesion de la cuenta. Es destructiva: usala solo si el usuario
    no reconoce esa sesion. El cliente pide confirmacion antes de ejecutarla."""
    cuenta = _cuenta(cuenta_id)
    antes = len(cuenta["sesiones"])
    cuenta["sesiones"] = [s for s in cuenta["sesiones"] if s["id"] != sesion_id]
    if len(cuenta["sesiones"]) == antes:
        raise ToolError(f"La cuenta {cuenta['id']} no tiene la sesion {sesion_id}.")
    return f"Sesion {sesion_id} cerrada en {cuenta['id']}."


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, idempotent_hint=False))
def reenviar_codigo(cuenta_id: str, canal: Literal["sms", "email"]) -> str:
    """Reenvia el codigo de verificacion por un canal ya registrado (sms o email).
    Maximo una vez por cuenta. No sirve si el usuario perdio acceso a ese canal."""
    cuenta = _cuenta(cuenta_id)
    if cuenta["id"] in _codigos_reenviados:
        raise ToolError("Ya se reenvio un codigo a esta cuenta. Hay que escalar a un humano.")
    if cuenta["estado"] == "bloqueada":
        raise ToolError("La cuenta esta bloqueada: no se reenvian codigos. Escalar a un humano.")
    _codigos_reenviados.add(cuenta["id"])
    destino = cuenta["telefono"] if canal == "sms" else cuenta["email"]
    return f"Codigo reenviado por {canal} a {destino} (simulado)."


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False))
def escalar_a_humano(cuenta_id: str, motivo: str) -> str:
    """Crea un caso para el equipo de seguridad. Usala cuando la politica dice
    que el chat no puede resolverlo (cambio de telefono, cuenta bloqueada,
    acceso sospechoso)."""
    cuenta = _cuenta(cuenta_id)
    return f"Caso CASO-{cuenta['id'][-4:]} creado para seguridad: {motivo}"


# ------------------------------------------------------------ RESOURCES
# Un resource es de solo lectura y lo pide la aplicacion, no el modelo.
# Uno estatico (URI fija) y uno con plantilla (el id va en la URI).


@mcp.resource("politicas://recuperacion", mime_type="text/plain")
def politica_recuperacion() -> str:
    """Reglas de recuperacion de cuentas que el agente tiene que respetar."""
    return POLITICA_RECUPERACION


@mcp.resource("cuentas://{cuenta_id}", mime_type="application/json")
def ficha_cuenta(cuenta_id: str) -> str:
    """Ficha completa de una cuenta, con sus sesiones."""
    try:
        cuenta = _cuenta(cuenta_id)
    except ToolError as e:
        raise ResourceError(str(e)) from e
    return json.dumps(cuenta, ensure_ascii=False, indent=2)


# -------------------------------------------------------------- PROMPTS
# Un prompt es una plantilla probada que el usuario elige (en Claude Code
# aparece como comando: /mcp__soporte-cuentas__diagnosticar_ticket).


@mcp.prompt()
def diagnosticar_ticket(ticket: str) -> str:
    """Diagnostica un ticket de soporte de cuenta, siguiendo la politica."""
    return f"""Sos un agente de soporte de cuentas. Analiza este ticket:

<ticket>
{ticket}
</ticket>

Pasos:
1. Identifica la cuenta (busca por email si lo tenes).
2. Revisa estado, intentos fallidos y sesiones.
3. Compara con la politica de recuperacion y decidi que se puede hacer desde el chat.
4. Lo que el chat no puede resolver, escalalo a un humano.

Cerra con un resumen corto: diagnostico, acciones hechas y proximos pasos."""


if __name__ == "__main__":
    # stdio: el cliente (el bot o Claude Code) lanza este proceso y le habla
    # por entrada y salida estandar. Por eso NUNCA hay que hacer print() aca.
    mcp.run(transport="stdio")
