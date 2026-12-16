---
name: spec-new
description: "Start a formal spec for a large feature — writes requirements.md. Use only when the user asks for /spec-new."
---

<!-- Generado por `make agents` desde .claude/commands/spec-new.md: no lo edites aquí, edita el
     original y vuelve a correr `make agents`. Es el comando /spec-new de Claude Code para
     Codex ($spec-new), OpenCode y Cursor. -->

# Nueva especificación: lo que pidió el usuario

Estás abriendo una especificación formal. Esto es para features grandes o con
mucha incertidumbre; para una mediana usa `/spec-plan`, y para un cambio normal la
skill `kiro-feature` directamente. Si todavía no está claro qué se quiere, sugiere
antes `/spec-explore`.

## Pasos

1. Lee `PROJECT.md`. Si el dominio relevante no está descrito ahí, **pregunta al
   usuario antes de continuar**: no inventes entidades ni reglas.

2. Crea la carpeta con su número y la plantilla:

   ```bash
   make spec-new name=<slug> tipo=completo
   ```

   Deja `docs/specs/NNN-<slug>/requirements.md` a partir de
   `docs/specs/_plantillas/requirements.md`. Rellénala siguiendo sus comentarios.

3. Escribe los requisitos:
   - Forma `CUANDO <situación>, EL SISTEMA DEBE <comportamiento observable>`, cada
     uno **verificable**: si no se puede escribir un test que lo compruebe, está
     mal redactado. "Debe ser rápido" no es un requisito; "debe responder en menos
     de 300 ms con 10.000 registros" sí.
   - Cada uno con **prioridad**: P1 (imprescindible: con solo los P1 la feature ya
     sirve), P2 (importante), P3 (deseable). Al menos un P1.
   - Rellena **Supuestos** (lo que diste por hecho sin que el usuario lo dijera) y
     **Casos raros** (lista vacía, doble envío, sin permiso…, y qué debe pasar).

4. **Aclara antes de seguir.** Donde falte información, escribe
   `[ACLARAR: la pregunta]` en el sitio exacto. Después haz al usuario esas
   preguntas, **como mucho 5**, concretas y con opciones cuando se pueda. Escribe
   las respuestas en la spec y borra los marcadores. Lo que no se pueda decidir
   todavía va a "Preguntas abiertas".

5. Comprueba la spec en modo estricto y arregla lo que diga:

   ```bash
   make spec-check spec=NNN
   ```

6. Muestra al usuario un resumen: requisitos por prioridad, supuestos y casos
   raros. Pídele que revise y **marque él** la "Lista de control": tú nunca marcas
   esas casillas. **No pases a diseño ni escribas código todavía.** Cuando el
   usuario apruebe, continúa con `/spec-design`.
