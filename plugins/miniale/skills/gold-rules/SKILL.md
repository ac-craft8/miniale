---
name: gold-rules
description: The user's Gold Rules, in layers. Load BEFORE creating or editing any file of a repo (code, docs, README, CHANGELOG, configuration) and before each commit. Layer A always; layer B if the change touches code; layer C only inside the blimsey/blimseyBot repo.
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
6. Al terminar (A-E7): califica las reglas que aplican con ✅ / ❌ / -- y la fecha `yyyy-mm-dd`, sin escribirlo en el
   chat. Al usuario dile solo lo que falló, en palabras llanas (p. ej. «sin probar», "not tested yet"), sin números de
   regla ni marcas; dáselos solo si los pide.

Fuente, fecha y cómo se reparten las capas: `${CLAUDE_PLUGIN_ROOT}/knowledge/gold-rules/README.md`.
