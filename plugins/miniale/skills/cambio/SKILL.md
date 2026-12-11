---
name: cambio
description: Entregar un cambio cuando el usuario da la orden («aplica», «aplicalo», «adelante», «adelante con X», «implementa», «hazlo», «si, aplica»). Cambio + prueba + docs + CHANGELOG + commit, sin push.
when_to_use: Usar solo tras una orden explícita del usuario. Sin orden, decir en una línea lo que se haría y preguntar «¿estás listo?».
---

# Cambio (con orden del usuario)

1. Sin «aplica», «adelante» o «implementa» no se edita: di en una línea qué harías y pregunta «¿estás listo?».
2. Con la orden: skill miniale:modo con `libre`, y antes de editar skill miniale:gold-rules. Mira `git status` y `git diff`; respeta el trabajo ajeno.
3. Trabajo de ~15+ herramientas: agente miniale:obrero en el fondo (di antes el costo).
4. Un concepto por commit. Cambio mínimo, sin extras.
5. Prueba que lo demuestra; córrela y di cuántas pasan.
6. Docs que digan lo que hay (README o el doc del archivo) y una entrada arriba en CHANGELOG.md:
   `- [área] qué cambió — por qué (pedido del usuario «cita»)`.
7. Commit con rutas explícitas (nunca `git add -A`), mensaje en español con la cita de su pedido. Sin Co-Authored-By ni «Generated with». Push solo si el usuario lo pide.
8. Cierra con UNA línea: qué quedó (hash) · qué falta · dónde verlo.
