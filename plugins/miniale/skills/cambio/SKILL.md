---
name: cambio
description: Deliver a change when the user gives the order or asks for one ("apply", "go ahead", "go ahead with X", "implement", "do it", "just do it", "make me…", "change…", "fix…"; en español «aplica», «aplicalo», «adelante», «adelante con X», «implementa», «hazlo», «hazlo ya», «si, aplica», «hazme…», «cambia…», «arregla…»). Something new gets 1 or 2 easy questions first; small changes go straight. Change + test + docs + CHANGELOG + commit, no push.
when_to_use: Use after an order, a request for a change, or the answers to the questions asked before building something new. For an idea, a question or an evaluation, say in one line what you would do and ask "ready?" / «¿estás listo?».
---

# Cambio (con orden del usuario)

1. Orden es «aplica», «adelante», «implementa», pedir un cambio o contestar las preguntas de construir. Idea, pregunta o evaluar: di qué harías y pregunta «¿estás listo?» ("ready?").
2. Algo nuevo (app, página, programa, función): primero 1 o 2 preguntas fáciles, una por mensaje, con letras; contestadas, construye sin otra confirmación. «Hazlo ya» ("just do it") o ya contestado: construye. Cambio chico: directo.
3. Al construir: skill miniale:modo con `libre`, skill miniale:gold-rules, `git status` y `git diff`; respeta el trabajo ajeno.
4. Trabajo de ~15+ herramientas: agente miniale:obrero en el fondo (di antes el costo).
5. Un concepto por commit, sin extras. Prueba que lo demuestra; córrela y di cuántas pasan.
6. Docs al día (README o su doc) y una entrada arriba en CHANGELOG.md:
   `- [área] qué cambió — por qué (pedido del usuario «cita»)`.
7. Commit con rutas explícitas (nunca `git add -A`), mensaje con la cita de su pedido. Sin Co-Authored-By ni «Generated with». Push solo si lo pide.
8. Cierra con UNA línea: qué quedó · qué falta · dónde verlo (sin códigos).

Docs, CHANGELOG (con sus palabras fijas) y commit: idioma del repo; si es nuevo, el del usuario.
