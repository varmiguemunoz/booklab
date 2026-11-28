---
description: Lámpara nocturna. BookLab's library and reader. The night of Atlas nocturno lit by one warm reading lamp, the orange of the logo.
colors:
  abyss: "#100d1f"
  night: "#171329"
  night-raised: "#1e1937"
  line: "#2e2750"
  star: "#f7f5ff"
  ink: "#c9c2de"
  mute: "#a39cc0"
  ember: "#f17a1a"
  ember-hover: "#f58c35"
  ember-soft: "#f5b27a"
  parchment: "#f1e1c9"
  teal: "#23ccb7"
  coral: "#f28b98"
  paper: "#f6efe2"
  paper-raised: "#ece3d2"
  paper-line: "#d9cdb8"
  paper-ink: "#2a2438"
  paper-mute: "#5b5470"
  paper-ember: "#a8470b"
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

# Design System: BookLab · Lámpara nocturna

## Overview

BookLab is read at night, so it inherits the night of Atlas nocturno and adds one thing: a warm
reading lamp, the orange of the logo. Darkness and restraint give focus; the lamp marks the one
place to act or the number that matters. Library and book page are **Operate** surfaces (get the
book ready); the reader is a **Read** surface (understand the book). The world owns the frame,
never the reading column.

## Colors

### Proportion (binding)

- Night, about 85%: abyss, night, night-raised (code blocks, the import zone).
- Starlight, about 10%: star for headings, ink for reading (10.6:1 on night), mute for fine print
  (7.0:1).
- Ember #F17A1A, about 3%: the primary button (with abyss text, 6.9:1), links, focus rings, the
  progress line. Never a filled band, never white text on ember (2.6:1).
- Ember-soft: hover on links, the "Añadido por BookLab" label.
- Teal, under 1%: only the live dot while a chapter is converting.
- Coral: errors only.
- Purple from Atlas nocturno is retired: 2.7:1 on night fails AA.

### Paper theme (reader, light)

Paper ground, paper-ink text (13:1), paper-mute (6.2:1), paper-ember for links and the lamp
(5.1:1). Same layout, same type. Chosen by `prefers-color-scheme` the first time, then by the
reader's toggle.

### Named rules

- One action color: ember.
- The logo keeps its own cream and orange; never recolor or stretch it.
- No starfield or glow inside the reader; the frame may carry it, the column never.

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
label "Añadido por BookLab" in ember-soft, text in italic ink. The chapter wrap uses the same
treatment at full width.

### Code

Fira Mono on night-raised, hairline border, rounded sm, horizontal scroll, never wrapped.
Syntax colors from the palette: keywords ember-soft, strings teal, comments mute italic, numbers
parchment.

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
- Don't invent books, numbers or testimonials in empty states.
