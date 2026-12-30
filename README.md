# claude-architect-lab

Mi laboratorio de preparación para **Claude Certified Architect – Foundations (CCA-F)**: un módulo por cada tema del examen, construido sobre un dominio que conozco bien, **cuentas y autenticación**, con datos 100 % ficticios.

| Módulo | Qué hace | Stack | Estado |
|---|---|---|---|
| [`00-setup`](00-setup) | Ejemplos de la API: system prompts, temperature, streaming, salida estructurada | Python + Claude API | ✅ |
| [`02-mcp-server`](02-mcp-server) | Servidor MCP de soporte de cuentas + bot agente con confirmación humana | Python + MCP | ✅ Python · 🔜 Java |
| `01-extraction` | Extracción de tickets con validación de esquema y reintentos | Python + Claude API | 🔜 |
| `03-support-agent` | Agente de recuperación de cuenta con el Agent SDK | Agent SDK | 🔜 |
| `04-bedrock` | El mismo flujo, llamando a Claude por AWS Bedrock | Java + AWS SDK | 🔜 |

## Certificados

- ✅ Building with the Claude API (Claude Academy)
- 🔄 Build an MCP server · MCP: Advanced topics (Claude Academy)
- 🔜 AWS Certified AI Practitioner

## Requisitos

Python 3.11+ y una API key de Anthropic en un archivo `.env` en la raíz (`ANTHROPIC_API_KEY=...`). Ese archivo nunca se sube.
