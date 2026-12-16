# Primeros pasos

## Requisitos

- Docker con el plugin `compose` v2
- Python 3.12+
- git

`setup.sh` comprueba todo esto antes de tocar nada, e instala `uv` si falta.

## Crear un proyecto

```bash
git clone https://github.com/pepeajcu/framework-kiro.git mi-proyecto
cd mi-proyecto
./setup.sh
```

El instalador pregunta el nombre, el slug, la descripción, el dominio, el
proveedor de correo y los puertos. Los valores por defecto de los puertos son el
**primer puerto libre** que encuentra, no el canónico: si ya tienes otro Postgres
en el 5432, Kiro usa el 5433 sin que tengas que enterarte.

Después genera `.env` con secretos aleatorios, personaliza los archivos, levanta
PostgreSQL, aplica las migraciones y compila el CSS.

### Modo no interactivo

Útil para scripts y CI:

```bash
./setup.sh --non-interactive \
  --name "Mi Proyecto" \
  --description "Descripción corta del proyecto" \
  --domain midominio.com \
  --email-provider resend
```

`./setup.sh --help` lista todas las opciones.

### Historial de git

El instalador pregunta qué hacer con el historial:

- **`fresh`** — borra el historial de Kiro y empieza limpio. Lo normal.
- **`upstream`** — conserva Kiro como remote `upstream`, lo que habilita
  `make upgrade` para traer mejoras del framework más adelante. Ver
  [actualizar](upgrading.md).
- **`keep`** — no toca git.

## El día a día

```bash
make dev        # arrancar con recarga automática
make check      # lint + tipos + css + diseño + arquitectura + tests + migraciones — antes de cada commit
make help       # todos los comandos
```

Instala los hooks de pre-commit una vez por clon:

```bash
uv run pre-commit install
```

## Antes de pedirle la primera feature a la IA

Abre Claude Code u OpenCode en el proyecto y corre `/kiro-init`. Te entrevista
para rellenar `PROJECT.md` (entidades, reglas de negocio, decisiones ya
tomadas — es lo que el agente lee para no inventarse tu dominio) y `DESIGN.md`
(colores de marca, estilo —minimalista, premium, brutalista…—, tipografía,
arquetipos, **firma visual** y logo; es lo que evita que tu proyecto se vea
igual que todos). Para el diseño te propone **tres direcciones contrastadas**
(segura, atrevida, experimental): elige una y la aplica en `design.toml`
(`make design build`), de modo que puedes verla en `/_design` antes de seguir.
Si tienes logo, dale la ruta o la URL: se guarda en `app/static/brand/` y
aparece en la cabecera y como favicon. Después te explica las dos formas de
pedir una feature a partir de ahí:

- **Golden path directo** — para un cambio normal: lo pides tal cual y el
  agente sigue solo las 8 capas del golden path (`kiro-feature`).
- **Desarrollo acompañado (specs)** — el agente escribe primero un plano y
  espera tu aprobación antes de programar:
  - feature mediana, o un cambio o bug: `/spec-plan` → `/spec-build` (una
    aprobación);
  - feature grande o con requisitos ambiguos: `/spec-new` → `/spec-design` →
    `/spec-tasks` → `/spec-build` (tres aprobaciones);
  - si aún no sabes bien qué quieres, `/spec-explore` compara opciones sin
    escribir nada, y al terminar `/spec-verify` da una segunda opinión.

  Cómo son los planos, sus estados y `make specs`: [`docs/specs/README.md`](specs/README.md).

Antes de pedir la primera, vale la pena leer `app/routers/notes.py` y sus
capas (modelo, migración, repositorio, schema, servicio, plantillas, tests):
es un ejemplo real y completo del golden path, no solo el fragmento de código
de la skill. Está marcado como removible si tu proyecto no lo necesita.

## Problemas frecuentes

**El puerto ya está ocupado** — cambia `POSTGRES_PORT` o `APP_PORT` en `.env`.
Con varios proyectos en la misma máquina es lo habitual.

**`uv sync --frozen` falla con "Missing workspace member"** — el `uv.lock` no
corresponde al nombre del proyecto. Corre `uv lock`.

**El CSS no refleja mis cambios** — `make css`. Tailwind solo emite las clases
que encuentra en las plantillas; una clase nueva no existe hasta recompilar.

**PostgreSQL arranca en bucle** — si vienes de una versión anterior del volumen,
bórralo: `docker compose down -v`. PostgreSQL 18 cambió el punto de montaje.
