---
name: bug
description: When the user reports a failure ("it doesn't work", "still not working", "it stopped working", "that didn't work", "I tried, no luck", a pasted error; en español «no funciona», «sigue sin funcionar», «dejo de funcionar», «no funciono el hex», «ya probe y no»). Finds the root cause before patching; a small fix is done right away. Answers in one message.
when_to_use: Errors, failures, something that used to work and no longer does, odd results in hardware or code.
---

# Bug

1. Lee el error exacto o reprodúcelo tú (correr, abrir, medir); no se lo pidas al usuario si lo puedes hacer.
2. No supongas: lo que no viste, dilo como supuesto. Para fallas difíciles usa superpowers:systematic-debugging.
3. Causa raíz antes que parche.
4. UN mensaje, en el idioma del usuario: Sí / No / Casi (Yes / No / Almost) + la causa en palabras llanas + la evidencia (línea de log, número, archivo) + el arreglo.
5. Arreglo chico y causa vista: hazlo directo (skill miniale:cambio), sin preguntar. Arreglo grande, causa sin confirmar o modo lectura: propónlo, pregunta «¿estás listo?» ("ready?") y no edites sin «aplica» ("apply").
6. Si a medio camino sale otro error: un mensaje con solo ese error, y espera.
