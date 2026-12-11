---
name: gold-rules
description: Gold Rules del usuario por capas. Cargar ANTES de crear o editar cualquier archivo de un repo (código, docs, README, CHANGELOG, configuración) y antes de cada commit. Capa A siempre; capa B si el cambio toca código; capa C solo dentro del repo blimsey/blimseyBot.
when_to_use: Before any Edit, Write or commit inside a git repo; before creating code or repo files; when re-grading rules after a change.
---

# Gold Rules del usuario

Las reglas son del usuario, en sus palabras. Cada una conserva su número de origen: `B26 (oro 26)` es la regla 26.

1. **Siempre**: lee `${CLAUDE_PLUGIN_ROOT}/knowledge/gold-rules/capa_a.md` (capa A, todo repo).
2. **Si el cambio toca código** (cualquier archivo de un programa): lee también
   `${CLAUDE_PLUGIN_ROOT}/knowledge/gold-rules/capa_b.md` (capa B). Un diff de solo comentarios se salta B-E8, B-E9 y
   B-E12, no el resto.
3. **Solo si el repo es blimsey** (la carpeta raíz del repo o su remoto git se llama `blimsey` o `blimseyBot`): lee
   también `${CLAUDE_PLUGIN_ROOT}/knowledge/gold-rules/capa_c.md` (capa C). En cualquier otro repo, NO la leas.
4. Una capa ya leída en esta sesión no se vuelve a leer, salvo tras compactar o al cambiar de repo.
5. Cumple las reglas cargadas. Si una regla choca con lo que el usuario pidió, UNA pregunta corta antes de editar.
6. Al terminar (A-E7): califica las reglas que aplican con ✅ / ❌ / -- y la fecha `yyyy-mm-dd`, en el chat; muestra
   solo los ❌, en una línea cada uno, con el número de la regla.

Fuente, fecha y cómo se reparten las capas: `${CLAUDE_PLUGIN_ROOT}/knowledge/gold-rules/README.md`.
