# BookLab

Convierte libros técnicos en PDF en libros de estudio en español, solo con los capítulos que
importan para lo que quieres aprender. **Importar. Descubrir. Seleccionar. Aprender.**

## Arrancar

```bash
uv sync                      # instala dependencias (Python 3.10+)
cp .env.example .env         # pon tu OPENAI_API_KEY
make dev                     # http://localhost:5050
```

Para `make fmt` y `make check` necesitas también `brew install biome`.

## Cómo se usa

1. Importa un PDF en la biblioteca.
2. Escribe qué quieres aprender y pulsa **Sugerir capítulos**.
3. Ajusta la selección y pulsa **Procesar selección**. Puedes leer el primer capítulo mientras
   se procesan los demás.
4. **Leer** abre el lector; **Exportar HTML** descarga un archivo único que funciona sin BookLab.

## Dónde vive todo

```
books/<libro>/
├─ source.pdf            el original
├─ cover.png             portada
├─ book.json             estructura, objetivo y selección
└─ chapters/06/01.md     una sección convertida (Markdown editable a mano)
              wrap.md    cierre del capítulo
```

Una sección está lista si su `.md` existe. Borra un archivo y vuelve a procesar para
regenerarlo. `books/` nunca se sube a git.

## Código

| Ruta | Qué hace |
|---|---|
| `app.py` | rutas HTTP, sin lógica |
| `booklab/config.py` | ajustes del entorno |
| `booklab/paths.py` | dónde vive cada archivo de un libro y escritura segura |
| `booklab/library.py` | importar, guardar, seleccionar y medir progreso |
| `booklab/pdf.py` | metadatos, capítulos, secciones y portada de un PDF nuevo |
| `booklab/text.py` | texto limpio de un rango de páginas, con el código cercado |
| `booklab/ai.py` | las tres llamadas al modelo |
| `booklab/jobs.py` | cola en segundo plano que convierte capítulos |
| `booklab/render.py` | Markdown a HTML y recursos del export |
| `prompts/` | lo que se le dice al modelo; edítalo para cambiar el resultado |
| `templates/`, `static/` | interfaz (ver `DESIGN.md`) |

Reglas del código: `CODING_STANDARDS.md`. Vocabulario: `GLOSSARY.md`. Producto: `PRODUCT.md`.
`make check` formatea, revisa, corre los tests y vigila los límites de líneas.

PyMuPDF tiene licencia AGPL: sin problema para uso personal; para venderlo habría que cambiarla.
