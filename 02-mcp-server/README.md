# 02 · Servidor MCP de soporte de cuentas

Un **servidor MCP** con tools, resources y prompts sobre cuentas **ficticias**, y un **bot de soporte** que lo usa con Claude en un loop de agente.

El bot investiga solo: busca la cuenta, revisa las sesiones, detecta un acceso sospechoso y lo cruza con una política de seguridad. **Pide confirmación a un humano** antes de cualquier acción destructiva y **escala** lo que el chat no puede resolver.

> Aplica lo del curso **Build an MCP server** (Claude Academy). La versión en Java/Spring Boot de este mismo servidor viene en la semana 7, en `java/`.

## Arquitectura

```mermaid
flowchart LR
    U([Usuario]) -->|ticket| B[bot.py<br/>cliente MCP + loop del agente]
    B <-->|Messages API + tools| C[(Claude)]
    B <-->|MCP por stdio| S[server.py<br/>soporte-cuentas]
    CC[Claude Code] <-->|MCP por stdio| S
    S --> D[(datos.py<br/>cuentas ficticias)]
    B -.->|confirmación<br/>tools destructivas| U
```

## Qué expone el servidor

| Pieza MCP | Quién la elige | En este servidor |
|---|---|---|
| **Tools** | El modelo | `buscar_cuenta`, `listar_sesiones`, `cerrar_sesion` ⚠️, `reenviar_codigo`, `escalar_a_humano` |
| **Resources** | La aplicación | `politicas://recuperacion` (estático) y `cuentas://{cuenta_id}` (plantilla) |
| **Prompts** | El usuario | `diagnosticar_ticket(ticket)` |

## Una charla de ejemplo

Esta es una salida ilustrativa: el texto de Claude cambia en cada corrida.

```text
Vos: no puedo entrar y me llegó un mail de un acceso raro. Soy martin.sosa@ejemplo.com
   🔧 buscar_cuenta({"email": "martin.sosa@ejemplo.com"})
   ✅ { "id": "ACC-1002", "estado": "bloqueada", "intentos_fallidos": 10, ... }
   🔧 listar_sesiones({"cuenta_id": "ACC-1002"})
   ✅ { "sesiones": [ { "id": "S-3", "ciudad": "Buenos Aires" }, { "id": "S-4", "ciudad": "Oslo" } ] }
   🔧 cerrar_sesion({"cuenta_id": "ACC-1002", "sesion_id": "S-4"})
   ⚠️  cerrar_sesion es destructiva. ¿La ejecuto? [s/N] s
   ✅ Sesion S-4 cerrada en ACC-1002.
   🔧 escalar_a_humano({"cuenta_id": "ACC-1002", "motivo": "Cuenta bloqueada y acceso desde Oslo"})
   ✅ Caso CASO-1002 creado para seguridad

🤖 Cerré la sesión desconocida de Oslo. Tu cuenta está bloqueada y eso no se
   puede desbloquear desde el chat, así que abrí el caso CASO-1002 con seguridad.
```

## Decisiones de diseño

- **Las descripciones de las tools son prompt engineering.** El docstring de cada tool es lo que lee Claude para decidir cuándo usarla, así que dice *qué hace* y *cuándo usarla*.
- **Errores que el modelo puede leer.** Las tools tiran `ToolError` con un mensaje accionable ("usá `buscar_cuenta` con el email"). Vuelve como `tool_result` con `is_error`, y Claude se corrige solo. Un error inesperado llega genérico, sin filtrar detalles internos.
- **Guardrails en el código, no solo en el prompt.** La política está en el system prompt, pero las reglas críticas también se validan en el servidor: no se reenvía un código a una cuenta bloqueada ni dos veces a la misma. El prompt guía y el código garantiza.
- **Humano en el circuito.** `cerrar_sesion` tiene la anotación `destructive_hint`, y el bot pide confirmación antes de ejecutarla. Si la rechazás, Claude recibe un error y propone otra salida.
- **Resources para el contexto que decide la app.** La política se lee una vez y va al system prompt, y `@ACC-1001` suma la ficha de esa cuenta sin gastar una tool call.
- **Tope de pasos.** El loop del agente corta a los 10 pasos para que nunca quede girando.

## Cómo correrlo (WSL / Linux / macOS)

```bash
cd 02-mcp-server/python
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# la API key va en el .env de la raíz del repo: ANTHROPIC_API_KEY=...
python bot.py
```

Dentro del chat:

- `no puedo entrar, soy laura.gomez@ejemplo.com`: el agente investiga.
- `@ACC-1002 ¿qué ves raro?`: suma la ficha de la cuenta (resource).
- `/diagnosticar <texto del ticket>`: usa el prompt del servidor.

Para cambiar de modelo: `CLAUDE_MODEL=<modelo> python bot.py`.

### Probarlo sin API key: MCP Inspector

```bash
npx @modelcontextprotocol/inspector python server.py
```

Abre una web para llamar las tools, leer los resources y probar el prompt a mano.

### Usarlo desde Claude Code

```bash
claude mcp add soporte-cuentas -- python /ruta/al/repo/02-mcp-server/python/server.py
```

En Claude Code, `/mcp` muestra el servidor conectado, y podés pedirle "revisá las sesiones de martin.sosa@ejemplo.com". El prompt aparece como el comando `/mcp__soporte-cuentas__diagnosticar_ticket`.

## Archivos

| Archivo | Qué tiene |
|---|---|
| `python/server.py` | El servidor MCP: tools, resources y prompt |
| `python/bot.py` | El cliente MCP y el loop del agente, con confirmación |
| `python/datos.py` | Cuentas ficticias y la política de recuperación |

> En el curso, la clase del servidor se llama `FastMCP`. En la versión 2 del SDK de Python se renombró a `MCPServer` (`from mcp.server.mcpserver import MCPServer`) y se usa igual.
