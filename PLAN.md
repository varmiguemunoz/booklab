# BookLab · Plan de desarrollo (ODD)

> **Importar. Descubrir. Seleccionar. Aprender.**
> App local en Python + Flask que convierte PDFs técnicos de cientos de páginas en libros de estudio en español, solo con los capítulos que importan para un objetivo de aprendizaje.

**Metodología: ODD (Outcome-Driven Development).** Cada fase se define por el **resultado** que tú puedes comprobar al terminarla, no por las tareas. Cada fase tiene objetivo, archivos que toca, tareas, trabajo de UI con Impeccable, tests unitarios, criterio de terminado y lo que queda fuera. Una fase no empieza hasta que la anterior cumple su criterio de terminado y `make check` pasa.

---

## 1. Reglas del proyecto (aplican a todas las fases)

| Regla | Cómo se cumple |
|---|---|
| Máx. **80 líneas por archivo** | `make check` falla si cualquier `.py`, `.js`, `.html` o `.css` pasa de 80 líneas. |
| **600–700 líneas** de código | Presupuesto por archivo (sección 3). Cuenta `.py`, `.js` y plantillas `.html`. CSS y tests van aparte, pero también ≤ 80 por archivo. |
| Comentarios | Máx. 1 línea. **Si un fragmento necesita más de 2 líneas de comentario, se refactoriza** (nombres mejores o función más pequeña). Se revisa en cada fase. |
| Linter | **ruff** (lint + format) para Python. **biome** (binario único, sin `node_modules`) para JS y CSS. |
| Tests | Solo **unitarios con pytest**. Nada de end-to-end ni navegador. |
| Sin sobreingeniería | Solo funciones y diccionarios. Sin clases, salvo que Flask lo exija. Sin helpers genéricos, sin capas de repositorio/servicio, sin ORM, sin base de datos. |
| Idioma | Código, nombres y comentarios en inglés. Interfaz y contenido generado en español. |
| UI/UX | **Impeccable obligatorio** en toda tarea visual: `shape` antes de construir, `critique`/`audit` después y `polish` al cierre. Se verifica con `impeccable shot`. |
| Datos | Todo en `books/` dentro del repo, ignorado por git. |
| Dependencias | 5 de runtime (`flask`, `pymupdf`, `openai`, `markdown-it-py`, `pygments`) y 2 de desarrollo (`pytest`, `ruff`). Nada más sin justificarlo. |

### Comandos (`Makefile`)

```make
dev:    uv run flask --app app run --debug --port 5050
fmt:    uv run ruff format . && uv run ruff check --fix . && biome format --write static
check:  uv run ruff format --check . && uv run ruff check . && biome check static \
        && uv run pytest -q && $(MAKE) lines
lines:  @find app.py booklab templates static -name '*.py' -o -name '*.js' \
        -o -name '*.html' -o -name '*.css' | xargs wc -l \
        | awk '$$2!="total" && $$1>80 {print "too long:",$$0; bad=1} END{exit bad}'
budget: @cat app.py booklab/*.py static/js/*.js templates/*.html | wc -l
```

### ruff (`pyproject.toml`)

```toml
[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "W", "F", "I", "B", "UP", "SIM", "N", "C90"]
mccabe.max-complexity = 8
```

`C90` con complejidad 8 obliga a funciones cortas y planas sin que haga falta revisarlo a mano.

---

## 2. Arquitectura

```
PDF ──► pdf.py (metadatos, outline → capítulos/secciones, portada)
          │
objetivo ─► ai.suggest_chapters() ──► selección en book.json ◄── tú ajustas
          │
jobs.py (1 hilo) ──► text.py (texto limpio de un rango) ──► ai.convert_section()
          │                                                   └► chapters/03/01.md …
          └──► al terminar el capítulo: ai.wrap_chapter() ──► chapters/03/wrap.md
          │
render.py (Markdown → HTML + Pygments) ──► reader.html ──► /read y export/index.html
```

`booklab/` es el núcleo y no importa Flask. `app.py` solo traduce HTTP ↔ funciones del núcleo.

### Estructura del repositorio

```
booklab/
├─ app.py                  # rutas Flask
├─ booklab/
│  ├─ __init__.py          # vacío
│  ├─ config.py            # rutas y variables de entorno
│  ├─ store.py             # book.json, archivos de sección, estado derivado
│  ├─ pdf.py               # metadatos, outline → capítulos/secciones, portada
│  ├─ text.py              # texto limpio de un rango de páginas
│  ├─ prompts.py           # los 3 prompts como constantes de texto
│  ├─ ai.py                # llamadas a OpenAI
│  ├─ jobs.py              # cola de procesamiento en un hilo
│  └─ render.py            # Markdown → HTML, armado del libro y export
├─ templates/
│  ├─ base.html            # <head>, fuentes, logo, slots
│  ├─ library.html         # biblioteca + importar
│  ├─ book.html            # objetivo → selección → progreso
│  └─ reader.html          # el libro (app y export)
├─ static/
│  ├─ css/tokens.css       # @font-face + variables de DESIGN.md
│  ├─ css/app.css          # biblioteca y página de libro
│  ├─ css/reader.css       # lector
│  ├─ css/code.css         # colores de sintaxis (clases de Pygments)
│  ├─ js/app.js            # polling del progreso
│  ├─ js/reader.js         # índice, navegación, tema, marcadores, progreso
│  ├─ fonts/               # woff2 + licencias OFL
│  └─ img/                 # logo.webp, favicon-32.png, favicon-512.png
├─ tests/
│  ├─ conftest.py          # fixture: PDF sintético con PyMuPDF
│  ├─ test_store.py
│  ├─ test_pdf.py
│  ├─ test_text.py
│  ├─ test_jobs.py
│  └─ test_render.py
├─ books/                  # datos (git-ignored)
├─ DESIGN.md               # sistema visual adaptado a BookLab
├─ PRODUCT.md              # contexto de producto (impeccable init)
├─ PLAN.md
├─ pyproject.toml
├─ Makefile
├─ .env.example            # OPENAI_API_KEY, OPENAI_MODEL, BOOKS_DIR=books
└─ .gitignore              # books/ .env .venv __pycache__ .ruff_cache .pytest_cache
```

---

## 3. Presupuesto de líneas

| Archivo | Máx. | Responsabilidad única |
|---|---:|---|
| `app.py` | 65 | 9 rutas, sin lógica |
| `booklab/config.py` | 12 | `BOOKS_DIR`, `OPENAI_MODEL`, carga de `.env` |
| `booklab/store.py` | 60 | leer/escribir JSON y Markdown de forma atómica, estado |
| `booklab/pdf.py` | 65 | outline → capítulos y secciones, portada, metadatos |
| `booklab/text.py` | 55 | extraer, quitar cabeceras/pies, cercar código |
| `booklab/prompts.py` | 45 | `SUGGEST`, `CONVERT`, `WRAP` |
| `booklab/ai.py` | 50 | `suggest_chapters`, `convert_section`, `wrap_chapter` |
| `booklab/jobs.py` | 45 | cola, worker, estado en memoria |
| `booklab/render.py` | 55 | Markdown → HTML, `build_book`, `inline_assets` |
| `templates/*.html` | 140 | base 20 · library 30 · book 55 · reader 35 |
| `static/js/*.js` | 90 | app 25 · reader 65 |
| **Total** | **~682** | |

Si un archivo se acerca a 80 líneas, se revisa su responsabilidad. **No** se parte en helpers.

---

## 4. Modelo de datos

### Carpeta de un libro

```
books/c-programming-language-3f9a/
├─ source.pdf              # copia del original
├─ cover.png               # página 1 a 110 dpi
├─ book.json               # única fuente de estado persistente
├─ chapters/
│  ├─ 03/
│  │  ├─ 01.md             # sección 1 convertida
│  │  ├─ 02.md
│  │  └─ wrap.md           # cierre del capítulo (añadido por BookLab)
│  └─ 05/…
└─ export/index.html       # se regenera en cada exportación
```

### `book.json`

```json
{
  "id": "c-programming-language-3f9a",
  "title": "The C Programming Language",
  "author": "Kernighan, Ritchie",
  "pages": 612,
  "goal": "",
  "chapters": [
    {
      "n": 3, "title": "Pointers and Arrays", "start": 88, "end": 121,
      "relevance": 5, "why": "Base para memoria dinámica y estructuras",
      "selected": true,
      "sections": [{ "n": 1, "title": "Pointers and Addresses", "start": 88, "end": 92 }]
    }
  ]
}
```

### Reglas de estado

- **Una sección está lista si existe su `.md`.** El progreso se calcula contando archivos, sin campos `status` que se desincronicen.
- Escritura **atómica**: se escribe `x.md.tmp` y luego `os.replace`. Nunca queda un archivo a medias.
- Solo vive en memoria (`jobs.py`) lo que está ocurriendo **ahora**: capítulo y sección en curso y último error.
- Progreso de **lectura**, marcadores y tema: `localStorage` del navegador, con clave `booklab:<id>:…`.
- `id` = slug del título + 4 caracteres de hash del archivo, sin colisiones.

---

## 5. Rutas (`app.py`)

| Método | Ruta | Hace |
|---|---|---|
| GET | `/` | biblioteca |
| POST | `/import` | guarda el PDF, analiza y redirige a `/books/<id>` |
| GET | `/books/<id>` | página del libro según su estado |
| POST | `/books/<id>/suggest` | guarda el objetivo, llama a la IA y redirige |
| POST | `/books/<id>/process` | guarda la selección y encola por relevancia |
| GET | `/books/<id>/status` | JSON para el polling |
| GET | `/books/<id>/cover` | `cover.png` |
| GET | `/books/<id>/read` | lector |
| GET | `/books/<id>/export` | descarga `index.html` autónomo |

Formularios HTML nativos (POST + redirect). JavaScript solo donde aporta: polling y lector.

---

## 6. Fases

### Fase 0 · Fundaciones

**Objetivo:** con `make dev` se abre BookLab vacío con su identidad visual, y `make check` pasa.

**Archivos:** `pyproject.toml`, `Makefile`, `.gitignore`, `.env.example`, `booklab/__init__.py`, `booklab/config.py`, `app.py` (solo `/`), `templates/base.html`, `templates/library.html` (estado vacío), `static/css/tokens.css`, `static/fonts/*`, `static/img/*`, `DESIGN.md`, `PRODUCT.md`.

**Tareas**
1. `uv init`, Python 3.12, dependencias de la sección 1. `uv sync`.
2. `brew install biome` y `biome init` con la configuración mínima en `biome.json`.
3. `.gitignore` con `books/` en la primera línea, `git status` limpio tras crear `books/`.
4. Copiar fuentes desde `bloomify.tech/public/fonts`: AlfaSlabOne-Regular, FiraSans Regular/Italic/Medium/SemiBold, FiraMono-Regular, Jersey15-Regular y sus 4 licencias. Bold y Mono-Medium no se usan.
5. Copiar `logo.webp`, `favicon-32.png` y `favicon-512.png` a `static/img/`.
6. **Adaptar DESIGN.md "Atlas nocturno" a BookLab:**
   - Se conservan colores, tipografía, `rounded`, `spacing` y las reglas de proporción.
   - Se eliminan los componentes de landing: precio, form-panel, sello de prueba, bitácora de ventas, copy en "usted" y Do's de PRODUCT.md de Bloomify.
   - Se añaden componentes BookLab: tarjeta de libro, fila de capítulo, línea de estado de proceso, lector, nota al margen "Añadido por BookLab", bloque de código y tabla.
   - Modos Impeccable: biblioteca y página de libro = **Operate**; lector = **Read**.
   - Regla del logo: crema y naranja viven **solo en el logo**, nunca se recolorea (ver decisiones abiertas).
7. `impeccable init` → `PRODUCT.md` (qué es BookLab, para quién, tono, qué nunca hace).
8. `tokens.css`: `@font-face` con `font-display: swap` y variables `--abyss`, `--night`, `--night-raised`, `--line`, `--star`, `--ink`, `--mute`, `--purple`, `--purple-soft`, `--deep`, `--teal`, `--coral`, tipografías y radios.

**Impeccable:** `init`, luego `shape library` (estado vacío) y `impeccable shot /`.

**Tests:** ninguno todavía. `make check` corre ruff, biome y el límite de líneas.

**Terminado cuando**
- `make dev` arranca en < 1 s y `/` muestra logo, estrellas y la invitación a importar con las fuentes correctas, sin fuentes del sistema como fallback visible.
- `make check` pasa y `git status` no muestra `books/`.
- DESIGN.md y PRODUCT.md existen y Impeccable los carga con `impeccable context`.

**Fuera de alcance:** importar PDFs.

---

### Fase 1 · Importar y biblioteca

**Objetivo:** arrastras un PDF de 600 páginas y en segundos aparece en la biblioteca con portada, título, autor y número de capítulos.

**Archivos:** `booklab/store.py`, `booklab/pdf.py`, rutas `/import` y `/books/<id>/cover`, `templates/library.html`, `static/css/app.css`, `tests/conftest.py`, `tests/test_store.py`, `tests/test_pdf.py`.

**Tareas**
1. `store.py`
   - `book_dir(id)`, `load(id)`, `save(book)` (atómico), `list_books()` ordenado por fecha de modificación.
   - `section_path(id, ch, sec)`, `write_section(...)` (atómico), `done_sections(book, ch)`.
   - `progress(book)` devuelve `{"done": x, "total": y}` sobre capítulos seleccionados.
   - `new_id(title, pdf_bytes)`.
2. `pdf.py`
   - `analyze(pdf_path)` devuelve `title`, `author` y `pages` desde `doc.metadata`, con el nombre de archivo como fallback.
   - `chapters_from_toc(toc, pages)`: usa `doc.get_toc()`, que da `[nivel, título, página]`.
     - Nivel de capítulo: el nivel 1; si tiene < 5 entradas (libro dividido en "Parts"), el nivel 2.
     - `end` = inicio de la siguiente entrada del mismo nivel − 1; la última llega a `pages`.
     - Secciones: entradas del nivel siguiente dentro del rango. Sin subniveles, bloques de 6 páginas.
   - Sin outline: bloques de 20 páginas titulados "Páginas 41–60". No hay heurísticas de fuentes en v1.
   - `render_cover(pdf_path, out)`: página 1 a 110 dpi con `page.get_pixmap(dpi=110)`.
3. `/import`: `<form enctype="multipart/form-data">` nativo. El `<input type=file accept=application/pdf>` ocupa toda la zona de soltar, así que no hace falta JS. Copia a `books/<id>/source.pdf`, `analyze`, `save`, redirige.
4. Biblioteca: grid de tarjetas con portada, título (Fira Sans 600), autor (mute), capítulos y dos progresos en Jersey 15 (proceso desde el servidor, lectura desde `localStorage` en Fase 5).

**Impeccable:** `shape library` (Operate) → construir → `critique library` → `impeccable shot /`.
- Estados: vacío, importando (botón deshabilitado con texto "Analizando…"), error de PDF inválido y lista.
- Nada encajonado: filas separadas por hairlines, jerarquía por brillo y espacio (regla de DESIGN.md).

**Tests unitarios**
- `conftest.py`: genera con PyMuPDF un PDF de 30 páginas con TOC de 2 niveles y otro sin TOC.
- `test_pdf`: rangos `start/end` correctos, fallback "Parts" → nivel 2, fallback sin outline y fallback de 6 páginas.
- `test_store`: `save`/`load` ida y vuelta, escritura atómica sin `.tmp` residual, `progress` y `new_id` estable.

**Terminado cuando**
- Un PDF real de ~600 páginas se importa en < 3 s en el M1 y la tarjeta muestra datos correctos.
- `book.json` refleja el outline real del libro (lo revisas con 2 de tus libros).
- Un archivo no-PDF muestra un error claro y no crea carpeta.
- `make check` pasa.

**Fuera de alcance:** IA, OCR de PDFs escaneados (solo se avisa si no hay texto).

---

### Fase 2 · Extracción de texto fiel

**Objetivo:** el texto de cualquier sección sale limpio, en orden y con el código intacto, listo para la IA.

**Archivos:** `booklab/text.py`, `tests/test_text.py`.

**Tareas**
1. `extract(pdf_path, start, end)` devuelve texto Markdown-ish de ese rango.
2. Lectura con `page.get_text("dict")`: bloques → líneas → spans, con `font`, `flags` y `bbox`.
3. **Código:** una línea es monoespaciada si `flags & 8` o el nombre de fuente contiene `Mono`, `Courier` o `Code`. Las líneas consecutivas monoespaciadas se envuelven en ` ``` `. La indentación se reconstruye con `round((x0 - min_x0) / ancho_carácter)` espacios.
4. **Cabeceras y pies:** se descartan las líneas cuyo texto normalizado (sin dígitos) aparece en > 50 % de las páginas del rango, y las líneas que son solo un número.
5. **Figuras:** las imágenes se sustituyen por `[Figura en pág. N]` para que la IA las referencie.
6. Une guiones de fin de línea (`memo-\nria` → `memoria`) solo fuera de bloques de código.

**Impeccable:** no aplica.

**Tests unitarios (`test_text`)**
- La cabecera repetida desaparece y el texto de cuerpo se mantiene.
- Un bloque de código con 2 niveles de indentación conserva los espacios y sale cercado.
- Los guiones se unen en prosa pero no dentro del código.
- Una imagen produce el marcador de página.

**Terminado cuando**
- Revisas a ojo 3 secciones de tus libros con `uv run python -c "from booklab.text import extract; print(extract(...))"`: el código compila mentalmente y no aparecen cabeceras.
- `make check` pasa.

**Fuera de alcance:** fórmulas complejas (salen como texto plano) y tablas reconstruidas (salen como líneas; la IA las rearma en Fase 4).

---

### Fase 3 · Objetivo y selección con IA

**Objetivo:** escribes qué quieres aprender y en < 30 s ves los capítulos recomendados con relevancia y motivo, los ajustas y queda guardado.

**Archivos:** `booklab/prompts.py` (`SUGGEST`), `booklab/ai.py` (`suggest_chapters`), rutas `/suggest` y `/process` (solo guardar), `templates/book.html`.

**Tareas**
1. **Verificar en la documentación vigente de OpenAI** el modelo y la API (Responses + Structured Outputs con `json_schema`). Se fija en `.env` como `OPENAI_MODEL`, nunca en código.
2. `suggest_chapters(book, goal)`
   - Entrada: título, autor, objetivo y, por capítulo, `n`, título, páginas y los primeros ~600 caracteres de su primera página (vía `text.extract`).
   - Salida con esquema estricto: `[{n, relevance: 1-5, why: string ≤ 140, selected: bool}]`.
   - Se mezcla con `book["chapters"]` por `n`, sin reemplazar la estructura.
3. Prompt `SUGGEST`: rol de tutor técnico. Prioriza el objetivo, marca como no seleccionados los fundamentos que el usuario dice dominar, los capítulos de prólogo, índice y apéndices salvo que el objetivo los pida, y escribe `why` en español concreto ("Aporta: …").
4. `book.html`, estado **selección**:
   - Objetivo arriba (editable con "Reformular").
   - Lista ordenada por relevancia: numeral Jersey 15, título, páginas, `why` en Fira Sans italic mute y checkbox nativo.
   - Pie fijo: "Procesar N capítulos · ~P páginas", recalculado con 5 líneas de JS inline o en `app.js`.
5. `/process` guarda `selected` desde los checkboxes. Encolar llega en Fase 4.

**Impeccable:** `shape book-page` (Operate) → construir → `critique` → `clarify` (microcopy de objetivo y botones) → `impeccable shot /books/<id>`.
- Estado de espera mientras la IA responde: botón deshabilitado + texto "Leyendo el índice…". Sin spinners decorativos.
- Error de API (sin key o rate limit): mensaje en línea con la acción para resolverlo.

**Tests unitarios:** `test_store` amplía con la fusión de sugerencias en capítulos por `n`, conservando `start/end/sections`. La llamada real a OpenAI **no** se testea.

**Terminado cuando**
- Con tu objetivo de C real, la selección te parece sensata en ≥ 1 de 2 libros sin tocar nada, y la ajustas en < 1 min.
- Recargar la página conserva objetivo y selección.
- Costo de la llamada visible en consola (tokens de entrada/salida del objeto `usage`).

**Fuera de alcance:** procesamiento.

---

### Fase 4 · Procesamiento por secciones

**Objetivo:** pulsas "Procesar", ves el avance en vivo y puedes empezar a leer el primer capítulo mientras los demás siguen. Si cierras la app, al volver continúa donde quedó.

**Archivos:** `prompts.py` (`CONVERT`, `WRAP`), `ai.py` (`convert_section`, `wrap_chapter`), `booklab/jobs.py`, ruta `/status`, encolado en `/process`, `static/js/app.js`, `tests/test_jobs.py`.

**Tareas**
1. `jobs.py`
   - Un `queue.Queue` y **un** hilo daemon que se inicia con la app.
   - `enqueue(book_id)` añade los capítulos seleccionados por relevancia descendente.
   - `process_chapter(book, n, convert=ai.convert_section, wrap=ai.wrap_chapter)` salta las secciones cuyo `.md` existe, convierte las demás en orden, guarda cada una al terminarla y, si están todas, genera `wrap.md`.
   - Las funciones inyectables por argumento permiten testear sin mocks ni frameworks.
   - `STATE = {book_id: {"chapter", "section", "error"}}` en memoria. Un error en una sección se registra y el worker sigue con el siguiente capítulo.
2. `convert_section(book, chapter, section, source_text, previous_tail)`
   - Contexto: objetivo, título del libro, título del capítulo, lista de secciones del capítulo y los últimos ~1.500 caracteres de la sección anterior (terminología coherente).
   - Devuelve Markdown.
3. Prompt `CONVERT` (reglas no negociables):
   - Español técnico natural, fiel al autor. **No resumir**: conservar todos los conceptos, ejemplos, fórmulas y la profundidad.
   - Código **idéntico** al original; solo se añaden comentarios en español dentro del bloque.
   - Términos técnicos en inglés entre paréntesis la primera vez: "puntero (*pointer*)".
   - Estructura: `##` para la sección, `###` para subtemas, tablas GFM, código cercado con lenguaje.
   - La primera sección del capítulo abre con una introducción breve.
   - Figuras: "*Ver figura en pág. N del original.*"
   - **Blockquote (`>`) reservado exclusivamente para contenido añadido por BookLab** (analogías, aclaraciones que no son del autor). Así el lector puede distinguirlo sin código extra.
4. Prompt `WRAP`: recibe el Markdown ya convertido del capítulo y produce, entero como contenido añadido: conceptos clave, errores comunes, aplicaciones reales y resumen final.
5. `/status` devuelve `{chapters: [{n, done, total, running}], error}`.
6. `app.js`: si hay algo en curso, pide `/status` cada 3 s y actualiza los `[data-ch]` (numerales Jersey 15 y una barra hairline). Para al terminar.
7. `book.html`, estado **proceso**: por capítulo, título, `done/total`, estado ("En cola", "Sección 2 de 5", "Listo", "Error · Reintentar") y enlace "Leer" activo en cuanto hay 1 sección.

**Impeccable:** `shape` del estado de proceso → construir → `critique` → `harden book-page` (errores, reintento, cola vacía, key inválida).
- La "línea de estado" de DESIGN.md se convierte en la firma de BookLab: una línea en pixel font con lo que está ocurriendo ("Capítulo 3 · sección 2/5 · 04:12"), con teal **solo** en el punto vivo.

**Tests unitarios (`test_jobs`)**
- Con `convert` falso: solo se llaman las secciones sin `.md`.
- `wrap` se llama solo cuando están todas.
- Una excepción en `convert` queda en `STATE[...]["error"]` y no tumba el worker.
- La cola respeta el orden por relevancia.

**Terminado cuando**
- Procesas 3 capítulos reales. A los ~5 min el primero es legible mientras el resto avanza.
- Matas el servidor (`Ctrl+C`) en mitad de un capítulo, lo levantas, pulsas "Continuar" y **no** se repite ninguna sección hecha.
- Compruebas a mano en 2 secciones que no hay resumen encubierto: el código coincide con el PDF y ningún concepto del original falta.
- `make check` pasa.

**Fuera de alcance:** procesamiento paralelo (1 hilo basta y evita límites de rate). Se puede subir a 2 más adelante cambiando una constante.

---

### Fase 5 · Lector

**Objetivo:** el contenido se lee como un libro técnico editorial: tipografía excelente, código resaltado, tablas limpias, oscuro y claro, marcadores y progreso que se recuerdan.

**Archivos:** `booklab/render.py`, `templates/reader.html`, `static/css/reader.css`, `static/css/code.css`, `static/js/reader.js`, ruta `/read`, `tests/test_render.py`.

**Tareas**
1. `render.py`
   - `md = MarkdownIt("commonmark").enable("table")` con `highlight` mediante Pygments (`HtmlFormatter(nowrap=True)`). Se evita el preset `gfm-like` porque arrastra `linkify-it-py`.
   - `build_book(book)` devuelve los capítulos listos, cada uno con sus secciones en HTML, `wrap` aparte, minutos de lectura (palabras / 200) y anclas estables (`c3-s2`).
   - Los `blockquote` se renderizan como nota "Añadido por BookLab" solo con CSS, sin postproceso.
2. `reader.html`
   - Barra superior fina: logo pequeño, título del libro, % de lectura en Jersey 15, tema y marcador.
   - Índice lateral (capítulos → secciones) colapsable en pantallas estrechas.
   - Columna de lectura de **~68ch**. Un capítulo visible a la vez (`#c3`), anterior/siguiente al final.
   - Secciones aún sin procesar: "Generándose…" en mute.
3. `reader.js`
   - Cambiar de capítulo por hash, ← y → del teclado, estado activo en el índice.
   - Progreso por capítulo según el scroll, guardado con `booklab:<id>:progress`.
   - Marcadores en la sección visible: lista en el índice, con eliminar.
   - Tema oscuro/claro con `booklab:theme`, respetando `prefers-color-scheme` la primera vez.
   - Restaurar la última posición al abrir.
4. `reader.css`: Read mode.
   - Cuerpo Fira Sans 1.0625rem/1.65 en `--ink`. `h1` del capítulo en Alfa Slab One (único lugar grande), `h2`/`h3` en Fira Sans 600.
   - Código en Fira Mono sobre `--night-raised`, con hairline `--line`, scroll horizontal y sin ajuste de línea.
   - Tablas sin cajas, filas separadas por hairlines y cabecera en Fira Mono uppercase 0.06em.
   - Nota añadida: margen izquierdo en `--purple-soft`, etiqueta "Añadido por BookLab" en Fira Mono e itálica.
   - Fondo liso en el lector (sin estrellas ni nebulosas: concentración primero).
5. `code.css`: ~10 clases de Pygments (`.k`, `.s`, `.c`, `.n`, `.mi`, `.o`, `.p`, `.kt`, `.nf`, `.cp`) mapeadas a la paleta.
6. Biblioteca: `app.js` lee `booklab:<id>:progress` para pintar el % de lectura en la tarjeta.

**Impeccable:** `shape reader` en **modo Read** → construir → `typeset reader` (escala, medida, ritmo vertical) → `critique reader` → `audit reader` (contraste AA en ambos temas, foco visible, `prefers-reduced-motion`, navegación por teclado) → `impeccable shot` del capítulo con código y tabla, en ambos temas.

**Tests unitarios (`test_render`)**
- Un bloque ` ```c ` produce spans con clases de Pygments.
- Una tabla GFM produce `<table>`.
- Un `>` produce `<blockquote>`.
- Las anclas `cN-sM` son estables y únicas.
- El cálculo de minutos de lectura.

**Terminado cuando**
- Lees un capítulo entero de C en el lector sin fricción: código legible, tablas claras, sin saltos raros.
- Cierras y abres: vuelves al mismo punto, con marcadores y tema conservados.
- `audit` sin fallos de contraste ni de teclado.
- `make check` pasa.

**Fuera de alcance:** búsqueda dentro del libro, notas propias y subrayados.

---

### Fase 6 · Exportación autónoma

**Objetivo:** descargas un `index.html` que abres desde Finder, sin red y sin BookLab, y se ve y funciona igual que en la app.

**Archivos:** `render.py` (`inline_assets`), ruta `/export`, `reader.html` (bloque condicional `inline`).

**Tareas**
1. La misma plantilla `reader.html` con `inline=True`: `<style>` con `tokens.css + reader.css + code.css` y `<script>` con `reader.js` en lugar de `<link>`/`<script src>`.
2. `inline_assets(css)` reemplaza cada `url(/static/fonts/x.woff2)` por un data URI base64 (una regex). El logo también va en base64.
3. Solo se incluyen secciones procesadas. Las pendientes se omiten del índice.
4. Se guarda en `books/<id>/export/index.html` y se envía con `Content-Disposition: attachment; filename="<slug>.html"`.
5. `localStorage` funciona en `file://` (origen propio del archivo), así que progreso y marcadores también funcionan en el export.

**Impeccable:** `impeccable shot` del export abierto como archivo, comparado con `/read`.

**Tests unitarios:** en `test_render`, tras `inline_assets` no queda ninguna referencia a `/static/` y aparece `data:font/woff2;base64,`.

**Terminado cuando**
- Con el Wi-Fi apagado, el export abre con todas las fuentes, el resaltado y la navegación.
- Tamaño razonable: ~150 KB de assets + el texto (un libro típico < 2 MB).
- `make check` pasa.

**Fuera de alcance:** EPUB/PDF.

---

### Fase 7 · Pulido y cierre

**Objetivo:** BookLab se siente terminado: sin estados rotos, sin código sobrante y dentro de presupuesto.

**Tareas**
1. `impeccable polish` en biblioteca, página de libro y lector.
2. `impeccable harden` en todo el flujo:
   - Sin `OPENAI_API_KEY`: aviso en la biblioteca con el paso a seguir.
   - PDF escaneado (sin texto en las primeras 10 páginas): aviso y no se ofrece procesar.
   - PDF protegido con contraseña: error claro.
   - Rate limit o timeout: la sección queda con error reintentable.
3. `impeccable audit` final + `critique` de las tres superficies.
4. Revisión de código:
   - `make budget` ≤ 700 y `make lines` sin archivos de más de 80 líneas.
   - Ningún comentario de más de 1 línea, ningún bloque que "necesite explicación".
   - Sin funciones no usadas (`ruff` + lectura manual).
5. `README.md`: qué es, `uv sync`, `.env`, `make dev`, dónde viven los datos. Una página.

**Terminado cuando**
- Haces el recorrido completo con un libro nuevo sin consultar el código: importar → objetivo → seleccionar → procesar → leer → exportar.
- `make check` pasa y `make budget` ≤ 700.

---

## 7. Decisiones abiertas

| # | Tema | Mi default | Por qué preguntarte |
|---|---|---|---|
| 1 | **Tema claro** | Oscuro por defecto (Atlas nocturno) + tema claro "día" con las mismas tintas sobre fondo papel | DESIGN.md solo define oscuro y para leer de día cansa |
| 2 | **Color del logo** | El naranja y el crema viven solo en el logo; la acción sigue siendo púrpura | El logo no comparte paleta con Atlas nocturno. Alternativa: adoptar el naranja como único acento de BookLab en lugar del púrpura |
| 3 | **Trato en la UI** | "Tú" | Es tu herramienta personal; DESIGN.md exigía "usted" para Bloomify |
| 4 | **Modelo OpenAI** | Se fija en Fase 3 tras revisar la documentación vigente | Coste vs. calidad de traducción |
| 5 | **Fórmulas** | Texto plano y código, sin KaTeX | KaTeX añade peso y complica el export |
| 6 | **Licencia PyMuPDF** | AGPL, sin problema para uso personal | Si algún día vendes BookLab hay que cambiar de librería o licenciar |

## 8. Riesgos

| Riesgo | Mitigación |
|---|---|
| El código del PDF pierde indentación | Reconstrucción por `bbox` (Fase 2) + regla "código idéntico" en el prompt + verificación manual en Fase 4 |
| La IA resume en vez de convertir | Una llamada por sección (no por capítulo), prompt "no resumir" y verificación manual del criterio de terminado |
| Outline ausente o pobre | Fallback por bloques de páginas; la selección sigue funcionando |
| Contenido inventado mezclado con el autor | Blockquote reservado para lo añadido y `wrap.md` marcado entero como añadido |
| Coste | Solo se procesa lo seleccionado; `usage` registrado por llamada |
| Superar 700 líneas | Presupuesto por archivo, `make budget` en cada fase; si algo no cabe, se recorta alcance, no se comprime código |

---

## 9. Cambios durante la implementación

| Plan original | Implementado | Por qué |
|---|---|---|
| `store.py` | `paths.py` + `library.py` | Un solo archivo pasaba de 80 líneas; se separó "dónde vive cada archivo" de "operaciones sobre libros". |
| `prompts.py` | `prompts/*.md` + `picks.schema.json` | Los prompts son texto, no código: se editan sin tocar Python. |
| Presupuesto contando todas las líneas | Líneas de código sin blancos ni comentarios | Las líneas en blanco de PEP 8 inflaban el conteo sin añadir lógica. El límite de 80 por archivo sí cuenta todo. |
| `.env` leído a mano | `python-dotenv` (soporte nativo de `flask run`) | Menos código propio. |
| Export guardado en `books/<id>/export/` | Se descarga directamente | No hacía falta una copia en disco. |
| Navegación con ← → | Enlaces anterior/siguiente al final del capítulo | Recorte para respetar el presupuesto. |
| Acento morado de Atlas nocturno | Naranja del logo (#F17A1A) | 6,5:1 de contraste frente a 2,7:1 del morado. |
| 3 archivos CSS | `fonts`, `tokens`, `app`, `library`, `book`, `reader`, `content`, `code` | Cada archivo ≤ 80 líneas y con una sola responsabilidad. |
