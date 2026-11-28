---
description: Papel. BookLab's library, book page and reader on warm paper, with one rust accent taken from the logo's orange.
colors:
  paper: "#f6efe2"
  paper-deep: "#efe6d6"
  raised: "#ece3d2"
  line: "#d9cdb8"
  ink-strong: "#1c1830"
  ink: "#2a2438"
  mute: "#5b5470"
  ember: "#a8470b"
  ember-hover: "#8f3c08"
  on-ember: "#fff8ee"
  code-ink: "#7a4a12"
  teal: "#0f7a6d"
  coral: "#b4233c"
  logo-ground: "#100d1f"
typography:
  display:
    fontFamily: "Alfa Slab One, Georgia, serif"
    fontSize: "3rem"
    fontWeight: 400
    lineHeight: 1.05
  title:
    fontFamily: "Fira Sans, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1.375rem"
    fontWeight: 600
    lineHeight: 1.25
  body:
    fontFamily: "Fira Sans, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.65
  small:
    fontFamily: "Fira Sans, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Fira Mono, ui-monospace, monospace"
    fontSize: "0.75rem"
    fontWeight: 400
    letterSpacing: "0.06em"
  code:
    fontFamily: "Fira Mono, ui-monospace, monospace"
    fontSize: "0.9rem"
    lineHeight: 1.6
  numeral:
    fontFamily: "Jersey 15, Fira Mono, monospace"
    fontSize: "1.25rem"
    lineHeight: 1
rounded:
  sm: "6px"
  lg: "14px"
spacing:
  measure: "68ch"
  gutter: "2rem"
  wrap: "1200px"
---

# Design System: BookLab · Papel

## Overview

BookLab is a place to read long technical texts for hours, so everything sits on warm paper with
dark ink, like a well-printed technical book. One accent, a rust tone darkened from the logo's
orange, marks the single place to act and the numbers that matter. Library and book page are
**Operate** surfaces (get the book ready); the reader is a **Read** surface (understand the book).
There is one theme only: no dark mode and no theme switch.

## Colors

### Proportion (binding)

- Paper, about 85%: paper (page), paper-deep (top bar, sticky action bar), raised (code blocks,
  inputs, import zone).
- Ink, about 12%: ink-strong for headings (15:1 on paper), ink for reading (13:1), mute for fine
  print (6.2:1).
- Ember #A8470B, about 3%: the primary button (with on-ember text, 5.6:1), links, focus rings,
  relevance 4–5, the "Añadido por BookLab" label (5.1:1 on paper).
- Teal: only the live dot and the running state while a chapter is converting (4.6:1).
- Coral: errors only (5.7:1).

### Named rules

- One action color: ember. Never white text on the logo's bright orange (2.6:1).
- The logo keeps its own cream and orange on a small logo-ground plate; never recolor or stretch it.
- No texture or glow inside the reading column; the frame may carry a faint warm glow.

## Typography

- Alfa Slab One: the library heading and chapter titles in the reader. Large and scarce, one
  weight, never in running text.
- Fira Sans: everything read. 400 body, 600 titles, italic for the model's reasons and notes.
- Fira Mono: code, and small uppercase labels (table heads, "Añadido por BookLab").
- Jersey 15: numbers only: relevance, page counts, progress, reading minutes, chapter numbers.

## Layout

- Library: one column on a 1200px wrap, books as rows separated by hairlines, cover on the left.
  Nothing boxed except the import zone.
- Book page: goal at the top, chapter list as rows (checkbox, relevance numeral, title, pages,
  reason, status), a sticky footer with the action.
- Reader: contents rail on the left, a 68ch column, a thin top bar. One chapter on screen at a
  time.

## Components

### Status line (signature)

A single line in Jersey 15 and Fira Mono that says what is happening right now: "Capítulo 3 ·
sección 2 de 5", with the teal live dot. It appears on the book page and nowhere else.

### Margin note (signature)

Content added by BookLab is set as a note: a full hairline frame in line, a small uppercase
label "Añadido por BookLab" in ember, text in italic ink. The chapter wrap uses the same
treatment at full width.

### Code

Fira Mono on raised, hairline border, rounded sm, horizontal scroll, never wrapped.
Syntax colors from the palette: keywords ember, strings dark teal, comments mute italic, numbers
code-ink.

### Tables

No boxes: hairline rules between rows, head in label type.

## Do's and Don'ts

### Do

- Address the reader as "tú".
- Keep every number in Jersey 15.
- Theme the browser surfaces: selection in ember, caret in ember, focus rings in ember.

### Don't

- Don't put eyebrows or kickers above headings.
- Don't box content in cards; separate with hairlines and space.
- Don't use ember for large areas, or teal for anything that is not live.
- Don't add a dark theme or a theme switch.
- Don't invent books, numbers or testimonials in empty states.
