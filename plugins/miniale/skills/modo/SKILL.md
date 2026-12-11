---
name: modo
description: Fija el modo de la sesión. `lectura` cuando el usuario dice «no edites», «evalua», «solo lectura», «no toques nada»; `libre` cuando dice «aplica», «adelante», «implementa»; `estado` para ver cuál está.
argument-hint: lectura | libre | estado
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/modo.py" *)
---

# Modo

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/modo.py" "$0" --sesion "${CLAUDE_SESSION_ID}" --datos "${CLAUDE_PLUGIN_DATA}"`

- Lectura: no edites ni corras comandos que cambien archivos hasta que el usuario diga «aplica»; un hook lo niega.
- Libre: ya se puede editar, con la skill miniale:cambio.
- Si arriba dice «Modo sin guardar»: cumple la regla a mano y díselo al usuario en una línea.
