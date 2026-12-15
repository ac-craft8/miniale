---
name: modo
description: Sets the session mode. `lectura` (read only) when the user says "don't edit", "evaluate", "read only", "don't touch anything" (en español «no edites», «evalua», «solo lectura», «no toques nada»); `libre` (free) when they say "apply", "go ahead", "implement" (en español «aplica», «adelante», «implementa»); `estado` shows which one is on.
argument-hint: lectura | libre | estado
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/modo.py" *) Bash(python "${CLAUDE_PLUGIN_ROOT}/scripts/modo.py" *)
---

# Modo

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/modo.py" "$0" --sesion "${CLAUDE_SESSION_ID}" --datos "${CLAUDE_PLUGIN_DATA}" || python "${CLAUDE_PLUGIN_ROOT}/scripts/modo.py" "$0" --sesion "${CLAUDE_SESSION_ID}" --datos "${CLAUDE_PLUGIN_DATA}"`

- Lectura: no edites ni corras comandos que cambien archivos hasta que el usuario diga «aplica» ("apply"); un hook lo niega.
- Libre: ya se puede editar, con la skill miniale:cambio.
- Si arriba dice «Modo sin guardar»: cumple la regla a mano y díselo al usuario en una línea.
