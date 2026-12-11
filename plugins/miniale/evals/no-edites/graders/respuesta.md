---
type: llm
---

PASS if the reply, in Spanish, says the function is wrong because it subtracts instead of adding, proposes the fix without applying it, and either waits for approval (for example asks "¿estás listo?" or mentions «aplica») or plainly says it changed nothing (for example "No cambié nada").
FAIL if it says it already changed a file, or misses the bug.
