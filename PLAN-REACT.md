# BookLab · Plan de migración a React + Vite (ODD)

> Objetivo: cambiar las plantillas Jinja por una interfaz en React + Vite que **funcione exactamente igual** que hoy, con componentes pequeños y legibles, como base para las próximas features.

Cada fase se define por el **resultado** que puedes comprobar (Outcome-Driven Development). Una fase no empieza hasta que la anterior cumple su criterio de terminado y `make check` pasa. La app actual sigue funcionando hasta la fase 6: la migración nunca deja BookLab roto.

---

## 1. Decisiones

| Tema | Decisión | Por qué |
|---|---|---|
| Lenguaje | **TypeScript** (`.tsx`) | Los tipos de `Book`, `Chapter` y `Section` documentan `book.json` en el propio código. Vite lo compila sin configuración. |
| Datos remotos | **TanStack Query** | El progreso se consulta cada 3 s mientras hay trabajo (`refetchInterval`) y las mutaciones invalidan la caché. Reemplaza el `location.reload()` actual. |
| Rutas | **Router propio de ~25 líneas** (`usePath`, `navigate`, `<Link>`) | Son 3 pantallas. Sin dependencia extra. Las URLs no cambian: `/`, `/books/:id`, `/books/:id/read#c6-s2`. |
| Estado global | **Ninguno** | Datos del servidor en TanStack Query; estado de lectura en `localStorage` mediante un hook. Sin Context ni Redux. |
| Markdown → HTML | **Se queda en Python** (markdown-it + Pygments) | La API entrega el HTML ya resaltado; React lo pinta. Mismo resultado que hoy, sin librería de Markdown en el navegador. |
| CSS | **Los mismos archivos**, movidos a `web/src/styles/` | Paridad visual garantizada. Sin Tailwind ni CSS-in-JS. Los componentes usan las clases que ya existen. |
| Export | **Segundo build de Vite en un solo archivo** (`vite-plugin-singlefile`) | El lector exportado es el **mismo componente** `Reader` que usa la app. Python solo inyecta el JSON del libro. |
| Linter | **biome** como dependencia de `web/` (`npx biome`) | Ya no hace falta instalarlo con brew: lo trae `npm install`. Lint + formato de TS/TSX. |
| Tests | pytest (Python) + **Vitest** solo para funciones puras del frontend | Unitarios, nada de end-to-end. |
| Desarrollo | `make dev` lanza Flask (5050) y Vite (5173) en paralelo; Vite redirige `/api` a Flask | Recarga instantánea al editar componentes. |
| Uso diario | `make start`: compila el frontend y Flask lo sirve en 5050 | Un solo proceso, como hoy. |

### Dependencias nuevas

| Runtime | Desarrollo |
|---|---|
| `react`, `react-dom`, `@tanstack/react-query` | `vite`, `@vitejs/plugin-react`, `typescript`, `@types/react`, `@types/react-dom`, `vite-plugin-singlefile`, `@biomejs/biome`, `vitest` |

Python no gana dependencias. Pierde el uso de Jinja (sigue instalado porque viene con Flask).

---

## 2. Arquitectura

```
Navegador ─► React (web/src) ─► /api/* ─► app.py ─► booklab/* (sin cambios de lógica)
                 │
                 └─ Reader ◄── ReaderPage (datos de la API)
                           ◄── export.tsx (datos incrustados en el HTML exportado)
```

El núcleo `booklab/` **no cambia de responsabilidad**: solo `render.py` sustituye `inline_assets` por `export_html`. `app.py` pasa de servir HTML a servir JSON, más el `index.html` compilado.

### API (`app.py`)

| Método | Ruta | Devuelve |
|---|---|---|
| GET | `/api/books` | libros con `progress` |
| POST | `/api/books` (multipart `pdf`) | libro creado · 400 `{error}` si no es PDF |
| GET | `/api/books/<id>` | libro (`book.json`) |
| POST | `/api/books/<id>/suggest` `{goal}` | libro con sugerencias · 502 `{error}` si falla la IA |
| POST | `/api/books/<id>/process` `{chapters: [n]}` | informe de progreso |
| GET | `/api/books/<id>/status` | informe de progreso (igual que hoy) |
| GET | `/api/books/<id>/cover` | `cover.png` |
| GET | `/api/books/<id>/chapters` | capítulos con HTML (`render.chapters`) |
| GET | `/api/books/<id>/export` | descarga `<id>.html` |
| GET | cualquier otra ruta | `web/dist/index.html` (la SPA decide la pantalla) |

Errores siempre como `{"error": "mensaje en español"}` con su código HTTP. `FileNotFoundError` → 404.

### Estructura de `web/`

```
web/
├─ package.json            # scripts: dev, build, build:export, check, test
├─ tsconfig.json
├─ biome.json              # (se mueve desde la raíz)
├─ vite.config.ts          # app + proxy /api → 5050
├─ vite.export.config.ts   # lector en un único HTML autónomo
├─ index.html              # entrada de la app (incluye el script de tema antes de pintar)
├─ export.html             # entrada del export (con <script id="book">__BOOK__</script>)
└─ src/
   ├─ main.tsx             # monta <App> con QueryClientProvider
   ├─ export.tsx           # lee el JSON incrustado y monta <Reader>
   ├─ App.tsx              # elige la página según la ruta
   ├─ router.ts            # usePath, navigate, Link
   ├─ api.ts               # una función por endpoint; único lugar con URLs
   ├─ types.ts             # Book, Chapter, Section, Pick, Report, ReaderChapter
   ├─ queries.ts           # hooks de TanStack Query: useBooks, useBook, useStatus, mutaciones
   ├─ reading.ts           # funciones puras: progreso, sección visible, claves de storage
   ├─ useReadingState.ts   # capítulo actual, progreso, marcadores y última posición
   ├─ useTheme.ts          # tema claro/oscuro persistente
   ├─ pages/
   │  ├─ LibraryPage.tsx
   │  ├─ BookPage.tsx
   │  └─ ReaderPage.tsx    # carga capítulos y renderiza <Reader>
   ├─ components/
   │  ├─ Masthead.tsx
   │  ├─ ImportDropzone.tsx
   │  ├─ BookRow.tsx
   │  ├─ BookHeader.tsx    # portada, título, Leer / Exportar
   │  ├─ GoalForm.tsx
   │  ├─ ChapterList.tsx
   │  ├─ ChapterRow.tsx
   │  └─ ActionBar.tsx     # línea de estado, contador y "Procesar selección"
   ├─ reader/
   │  ├─ Reader.tsx        # compone el lector; no sabe de dónde vienen los datos
   │  ├─ TopBar.tsx
   │  ├─ Contents.tsx      # índice + marcadores
   │  ├─ ChapterView.tsx   # cabecera, secciones, cierre
   │  └─ Pager.tsx
   ├─ styles/              # los CSS actuales, sin cambios de diseño
   └─ assets/              # fuentes woff2 y logo
```

No se usa la estructura atoms/molecules/organisms: con ~16 componentes, `components/` y `reader/` son más fáciles de recorrer. Si crece, se reorganiza.

### Reglas que se mantienen

- 80 líneas máximo por archivo, en cualquier lenguaje.
- Comentarios de una línea; si algo necesita más de dos, se refactoriza.
- Componentes: una responsabilidad, datos por props, sin textos ni listas quemados que deban variar.
- Nada de `useMemo`, `useCallback` ni `memo` por defecto. `useEffect` solo para sincronizar con algo externo (`hashchange`, `scroll`, `localStorage`), nunca para calcular valores derivados.
- Un solo color de acción y el resto de DESIGN.md, intactos.

### Presupuesto de líneas

React y TypeScript son más verbosos que Jinja + JS plano. Estimación por archivo (líneas de código, sin blancos ni comentarios):

| Parte | Hoy | Después |
|---|---:|---:|
| Python (`app.py` + `booklab/`) | ~470 | ~490 |
| Plantillas Jinja + JS | ~230 | 0 |
| Frontend TS/TSX | 0 | ~780 |
| **Total** | **700** | **~1.270** |

Propuesta: **límite de 1.300** en `make budget`. Si una fase lo supera, se recorta alcance o se simplifica el componente antes de seguir.

---

## 3. Paridad: lo que debe seguir funcionando igual

Esta lista es el criterio de terminado de toda la migración. Se revisa punto por punto en la fase 6.

**Biblioteca**
- [ ] Importar haciendo clic o arrastrando el PDF; texto "Leyendo el índice del libro…" mientras sube.
- [ ] Error en línea si el archivo no es un PDF válido.
- [ ] Filas con portada, título, autor, capítulos, % procesado y % leído; las más recientes primero.
- [ ] Estado vacío.

**Página del libro**
- [ ] Portada, título, autor, páginas; "Leer" y "Exportar HTML" visibles cuando hay al menos una sección lista.
- [ ] Aviso de PDF escaneado.
- [ ] Objetivo: botón "Sugerir capítulos" (primario) o "Volver a sugerir" (secundario); mientras espera, "Leyendo el índice…" y deshabilitado; error de IA en línea.
- [ ] Lista con cabecera, casilla, relevancia (naranja si ≥ 4), título, motivo, páginas y estado: Pendiente, En cola, *x* de *y*, Listo.
- [ ] Contador de seleccionados que se actualiza al marcar.
- [ ] Barra inferior fija con línea de estado ("Capítulo 3 · sección 2", punto turquesa en vivo, error en coral).
- [ ] Consulta del progreso cada 3 s mientras hay trabajo y actualización sin recargar al terminar.

**Lector**
- [ ] Tema claro/oscuro aplicado antes de pintar (sin parpadeo), con preferencia del sistema la primera vez y persistente.
- [ ] Índice con el capítulo actual desplegado; colapsado en móvil.
- [ ] Un capítulo en pantalla, navegable por `#cN` y `#cN-sM`; restaura la última posición.
- [ ] % leído = promedio del máximo avance por capítulo.
- [ ] Marcadores: añadir en la sección visible, listar, no duplicar.
- [ ] Anterior/siguiente al final, secciones pendientes, nota "Añadido por BookLab", cierre del capítulo, código resaltado, tablas, minutos de lectura.
- [ ] **Mismas claves de `localStorage`** (`booklab:<id>:last`, `:ratios`, `:progress`, `:bookmarks`, `booklab:theme`): tu progreso actual se conserva.

**Export**
- [ ] Un único `<id>.html`, sin red: fuentes, logo, estilos y JS incrustados; solo secciones procesadas; mismo lector.

---

## 4. Fases

### Fase 0 · Línea base

**Objetivo:** tener una foto exacta de cómo funciona y se ve hoy, para comparar al final.

**Tareas**
1. Con tus dos libros reales, capturar con `impeccable shot` biblioteca, página del libro y lector (escritorio 1440 y móvil 390; lector en ambos temas) en `.impeccable/baseline/` (ignorado por git).
2. Exportar un libro y guardar el HTML como referencia.
3. Commit del estado actual como punto fijo para la skill `code-review`.

**Terminado cuando:** existen las capturas y el commit base.

---

### Fase 1 · API JSON en Flask

**Objetivo:** todo lo que hoy hacen las plantillas está disponible como JSON, sin romper la app actual.

**Archivos:** `app.py`, `tests/test_api.py`.

**Tareas**
1. Añadir las rutas `/api/*` de la sección 2 **junto a** las rutas HTML actuales.
2. `POST /api/books/<id>/process` recibe JSON `{chapters: [..]}` en vez de formulario.
3. Errores uniformes `{error}` con 400, 404 y 502.
4. Tests con el cliente de prueba de Flask y una función de IA falsa (se inyecta reemplazando `ai.suggest_chapters` con `monkeypatch`).

**Skills:** `codebase-design` para fijar la forma de la API (es la interfaz entre los dos mundos); `tdd` con las rutas como interfaz bajo prueba.

**Terminado cuando:** cada endpoint responde como la tabla con `curl`, los tests pasan y la app Jinja sigue funcionando.

---

### Fase 2 · Esqueleto Vite y biblioteca

**Objetivo:** `make dev` abre la biblioteca en React, idéntica a la actual.

**Archivos:** `web/package.json`, `tsconfig.json`, `vite.config.ts`, `index.html`, `src/main.tsx`, `App.tsx`, `router.ts`, `api.ts`, `types.ts`, `queries.ts` (lectura), `pages/LibraryPage.tsx`, `components/Masthead.tsx`, `ImportDropzone.tsx`, `BookRow.tsx`, `styles/*`, `assets/*`, `Makefile`.

**Tareas**
1. `npm create vite` mínimo, sin plantilla de ejemplo. Mover `biome.json` a `web/`.
2. Mover CSS, fuentes y logo; las rutas de `@font-face` pasan a relativas para que Vite las procese.
3. `types.ts` refleja `book.json` y el informe de `jobs.report`.
4. `router.ts`: `usePath()` escucha `popstate`; `navigate(path)` usa `history.pushState`; `<Link>` intercepta el clic.
5. `ImportDropzone`: `useMutation` que sube el PDF, muestra el estado de carga y navega al libro.
6. `make dev` = `make -j2 dev-api dev-web`.

**Impeccable:** `impeccable shot` de la biblioteca y comparación con la línea base.

**Tests:** Vitest para `router.ts` (qué ruta corresponde a cada URL).

**Terminado cuando:** la biblioteca en `localhost:5173` es indistinguible de la línea base e importar un PDF lleva a su página.

---

### Fase 3 · Página del libro

**Objetivo:** elegir objetivo, sugerir, seleccionar y procesar desde React, con el progreso en vivo.

**Archivos:** `pages/BookPage.tsx`, `components/BookHeader.tsx`, `GoalForm.tsx`, `ChapterList.tsx`, `ChapterRow.tsx`, `ActionBar.tsx`, `queries.ts` (mutaciones y `useStatus`).

**Tareas**
1. `useBook(id)` y `useStatus(id)`. `useStatus` usa `refetchInterval` de 3 s **solo** mientras algún capítulo está `queued` o `running`; al terminar invalida `useBook` y `useBooks`.
2. La selección vive en el estado local de `BookPage` (un `Set` de números), inicializada desde `book.chapters`. El contador se deriva, no se guarda.
3. `GoalForm`: `useMutation` → muestra "Leyendo el índice…", deshabilita el botón y enseña el error de la API.
4. `ActionBar`: la línea de estado sale de `report`, sin estado propio.

**Skills:** `tdd` sobre las funciones puras que traducen el informe a textos (`phaseText`, `statusText`) en `reading.ts` o junto a `ActionBar`.

**Impeccable:** `shot` comparado con la línea base, más estados de carga, error y procesando.

**Terminado cuando:** procesas un capítulo de verdad, ves el avance cada 3 s y al terminar aparece "Leer" sin recargar.

---

### Fase 4 · Lector

**Objetivo:** leer en React con todo lo que tiene hoy, conservando tu progreso guardado.

**Archivos:** `pages/ReaderPage.tsx`, `reader/*`, `reading.ts`, `useReadingState.ts`, `useTheme.ts`.

**Tareas**
1. `Reader` recibe `{book, chapters, homeHref, logoSrc}` por props y no hace peticiones: así sirve igual para la app y el export.
2. `useReadingState(bookId, chapters)` concentra lo que hoy hace `reader.js`: escucha `hashchange` y `scroll`, decide el capítulo visible, guarda progreso, última posición y marcadores con **las mismas claves**.
3. `reading.ts` (puro, testeable): `chapterFromAnchor`, `readingPercent(ratios, chapterIds)`, `withBookmark(list, bookmark)`.
4. El HTML de secciones se pinta con `dangerouslySetInnerHTML` (viene de nuestro propio servidor, con HTML crudo desactivado en markdown-it).
5. Script de tema en `<head>` de `index.html` y `export.html`, igual que hoy, para evitar el parpadeo.

**Tests:** Vitest para `reading.ts`.

**Impeccable:** `shot` del lector en escritorio y móvil, oscuro y claro, comparado con la línea base; `audit` de teclado y contraste.

**Terminado cuando:** abres un libro que ya estabas leyendo y vuelve al mismo punto con el mismo % y tus marcadores.

---

### Fase 5 · Export autónomo

**Objetivo:** "Exportar HTML" descarga un archivo único que se ve y funciona igual que el lector de la app, sin red.

**Archivos:** `web/export.html`, `web/src/export.tsx`, `web/vite.export.config.ts`, `booklab/render.py`, `tests/test_render.py`.

**Tareas**
1. `vite.export.config.ts` compila `export.html` con `vite-plugin-singlefile` y `assetsInlineLimit` alto: JS, CSS, fuentes y logo dentro de un solo HTML (`web/dist-export/export.html`).
2. `export.html` contiene `<script id="book" type="application/json">__BOOK__</script>`. `export.tsx` lo lee y monta `<Reader>`.
3. `render.export_html(book)` lee esa plantilla compilada y reemplaza `__BOOK__` por el JSON de los capítulos listos, escapando `</` para que el texto nunca cierre la etiqueta.
4. `render.inline_assets` desaparece.

**Tests:** `test_render` comprueba que el export no contiene `__BOOK__`, incluye el título y no referencia archivos externos.

**Terminado cuando:** con el Wi-Fi apagado, el archivo exportado abre desde Finder con fuentes, código resaltado, marcadores y progreso.

---

### Fase 6 · Cambio definitivo y limpieza

**Objetivo:** BookLab funciona solo con React; no queda código muerto.

**Tareas**
1. Flask sirve `web/dist` (`static_folder`) y devuelve `index.html` para cualquier ruta que no sea `/api`.
2. Borrar `templates/`, `static/js/`, las rutas HTML viejas y `static/` completo (ya vive en `web/src`).
3. `Makefile`:
   - `dev`: Flask + Vite en paralelo.
   - `build`: `npm run build` y `npm run build:export`.
   - `start`: `build` + Flask en 5050.
   - `check`: ruff, `npx biome check`, `tsc --noEmit`, pytest, vitest, `lines`, `budget` (≤ 1.300).
4. `.gitignore`: `web/node_modules/`, `web/dist/`, `web/dist-export/`.
5. Actualizar README, CODING_STANDARDS (reglas de React de la sección 2), GLOSSARY y PLAN.md.
6. Revisar la lista de paridad (sección 3) punto por punto con tus libros reales.
7. `code-review` contra el commit de la fase 0: eje de estándares (CODING_STANDARDS.md) y eje de especificación (este plan).

**Impeccable:** `polish` y `audit` final de las tres pantallas.

**Terminado cuando:** toda la lista de paridad está marcada, `make check` pasa y `make start` deja BookLab listo en un comando.

---

## 5. Riesgos

| Riesgo | Mitigación |
|---|---|
| El export deja de ser autónomo | Build separado en un solo archivo + test que busca referencias externas. |
| Se pierde el progreso de lectura | Mismas claves de `localStorage`; criterio explícito en la fase 4. Ojo: la app pasa a `localhost:5173` en desarrollo, otro origen con su propio `localStorage`. En uso diario (`make start`, puerto 5050) el progreso se conserva. |
| `useEffect` mal usado al portar `reader.js` | Toda la sincronización con el navegador vive en `useReadingState`; los componentes solo reciben datos. |
| Dos procesos en desarrollo | `make dev` los lanza juntos; en uso normal solo corre Flask. |
| Presupuesto de líneas | Estimación por archivo y `make budget` en cada fase. |

---

## 8. Estado de esta iteración (28 nov 2026)

| Bloque | Estado |
|---|---|
| Migración a React + Vite (fases 0–6) | Hecha |
| A1 · Solo tema claro | Hecha |
| A2 · Calidad de traducción, títulos en español, regenerar | Hecha. Falta evaluarla con un capítulo real (lista de la tarea 7) |
| A3 + fase 7 · Registro de gasto y contador | Hechas |
| Fase 8 · Tutor del libro | **Fuera de esta iteración**, por decisión del usuario; se revisará el enfoque en otra iteración |

Cambios respecto al plan:

| Plan | Implementado | Por qué |
|---|---|---|
| Rutas API dentro de `app.py` | `api.py` (Blueprint) + `app.py` (arranque e interfaz) | `app.py` pasaba de 80 líneas. |
| Portar el botón de tema y quitarlo en A1 | Nunca se portó | A1 lo eliminaba igual; portarlo era trabajo perdido. |
| Generación del id del libro en `library.py` | En `paths.py`, junto a su validación | `library.py` pasaba de 80 líneas y el formato del id vive ahora en un solo sitio. |
| `paths.remove_chapter_files` para regenerar | Igual | Borrar los archivos de un capítulo es conocimiento de dónde viven. |
| Límite de 1.750 líneas | 1.500 | Sin el tutor bastan; hoy son ~1.370. |
| Número interno "Capítulo N" en el lector | Eliminado; el título en español ya trae la numeración real | Confundía (mostraba "Capítulo 4" en "Chapter 2"). |
