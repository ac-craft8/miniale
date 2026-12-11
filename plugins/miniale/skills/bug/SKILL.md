---
name: bug
description: Cuando el usuario reporta una falla («no funciona», «sigue sin funcionar», «dejo de funcionar», «no funciono el hex», «ya probe y no», un error pegado). Busca la causa raíz antes del parche y contesta en un solo mensaje.
when_to_use: Errores, fallas, algo que antes andaba y ya no, resultados raros en hardware o código.
---

# Bug

1. Lee el error exacto o reprodúcelo tú (correr, abrir, medir); no se lo pidas al usuario si lo puedes hacer.
2. No supongas: lo que no viste, dilo como supuesto. Para fallas difíciles usa superpowers:systematic-debugging.
3. Causa raíz antes que parche.
4. UN mensaje: Sí / No / Casi + la causa en palabras llanas + la evidencia (línea de log, número, archivo) + el arreglo propuesto + «¿estás listo?».
5. Sin «aplica» no editas (luego skill miniale:cambio).
6. Si a medio camino sale otro error: un mensaje con solo ese error, y espera.
