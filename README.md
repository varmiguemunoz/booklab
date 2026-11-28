# BookLab

Convierte libros técnicos en PDF en libros de estudio en español, explicados para alguien que ve
el tema por primera vez, solo con los capítulos que importan para lo que quieres aprender.
**Importar. Descubrir. Seleccionar. Aprender.**

## Arrancar

Necesitas `uv` (Python) y Node 20 o superior.

```bash
make install                 # uv sync + npm install
cp .env.example .env         # pon tu OPENAI_API_KEY
make start                   # compila la interfaz y abre BookLab en http://localhost:5050
```

Para desarrollar: `make dev` levanta Flask (5050) y Vite (5173) a la vez; abre
http://localhost:5173 y los cambios en `web/src` se ven al instante. Ojo: el progreso de lectura
se guarda por dirección, así que en 5173 no verás el que tienes en 5050.

## Cómo se usa

1. Importa un PDF en la biblioteca.
2. Escribe qué quieres aprender y pulsa **Sugerir capítulos** (también traduce los títulos).
3. Ajusta la selección y pulsa **Procesar selección**. Puedes leer el primer capítulo mientras se
   procesan los demás.
4. **Regenerar** rehace un capítulo listo con el prompt actual.
5. **Leer** abre el lector; **Exportar HTML** descarga un archivo único que funciona sin BookLab.
6. La biblioteca muestra los tokens usados y el gasto estimado, total y por libro.

## Dónde vive todo

```
books/
├─ usage.jsonl           una línea por llamada a OpenAI (tokens), para el contador de gasto
└─ <libro>/
   ├─ source.pdf         el original
   ├─ cover.png          portada
   ├─ book.json          estructura, objetivo, selección y títulos en español
   └─ chapters/06/01.md  una sección convertida (Markdown editable a mano)
                 wrap.md cierre del capítulo
```

Una sección está lista si su `.md` existe. `books/` nunca se sube a git.

## Código

| Ruta | Qué hace |
|---|---|
| `app.py` | arranca la API, la cola y sirve la interfaz compilada |
| `api.py` | rutas `/api/*`, sin lógica |
| `booklab/` | núcleo en Python: `library`, `paths`, `pdf`, `text`, `ai`, `jobs`, `render`, `usage` |
| `prompts/` | lo que se le dice al modelo; edítalo para cambiar cómo explica |
| `pricing.json` | precios por millón de tokens para estimar el gasto; actualízalo si OpenAI los cambia |
| `web/src/` | interfaz en React + TypeScript (ver `CODING_STANDARDS.md`) |

Reglas del código: `CODING_STANDARDS.md`. Vocabulario: `GLOSSARY.md`. Diseño: `DESIGN.md`.
`make check` revisa formato, lint, tipos, tests y límites de líneas.

## Ajustes en `.env`

| Variable | Para qué |
|---|---|
| `OPENAI_API_KEY` | tu clave |
| `OPENAI_MODEL` | modelo para todo (por defecto `gpt-6.2-sol`) |
| `OPENAI_REASONING_EFFORT` | opcional: `low`, `medium` o `high`. Más esfuerzo explica mejor y gasta más |
| `BOOKS_DIR` | carpeta de datos (por defecto `books`) |

PyMuPDF tiene licencia AGPL: sin problema para uso personal; para venderlo habría que cambiarla.
