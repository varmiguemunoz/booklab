from booklab import conversion, paths


def fake_convert(calls):
    def convert(book, chapter, section, previous_ending):
        calls.append((section["n"], previous_ending))
        return f"## Sección {section['n']}"

    return convert


def fake_wrap(texts):
    def wrap(book, chapter, chapter_text):
        texts.append(chapter_text)
        return "### Resumen"

    return wrap


def test_converts_only_the_sections_that_are_missing(book):
    paths.write_text(paths.section(book["id"], 1, 1), "## Ya convertida")
    calls = []
    conversion.process_chapter(book, book["chapters"][0], fake_convert(calls), fake_wrap([]))
    assert calls == [(2, "## Ya convertida"), (3, "## Sección 2")]


def test_the_wrap_is_written_from_the_whole_converted_chapter(book):
    texts = []
    conversion.process_chapter(book, book["chapters"][0], fake_convert([]), fake_wrap(texts))
    assert texts == ["## Sección 1\n\n## Sección 2\n\n## Sección 3"]
    assert paths.wrap(book["id"], 1).read_text() == "### Resumen"


def test_a_processed_chapter_is_not_converted_again(book):
    chapter = book["chapters"][0]
    conversion.process_chapter(book, chapter, fake_convert([]), fake_wrap([]))
    calls, texts = [], []
    conversion.process_chapter(book, chapter, fake_convert(calls), fake_wrap(texts))
    assert (calls, texts) == ([], [])


def test_a_chapter_stops_between_sections_when_told_to(book):
    calls, answers = [], iter([True, False])
    conversion.process_chapter(
        book,
        book["chapters"][0],
        fake_convert(calls),
        fake_wrap([]),
        keep_going=lambda: next(answers),
    )
    assert [section_n for section_n, _ in calls] == [1]
    assert not paths.wrap(book["id"], 1).exists()


def test_each_section_is_announced_before_it_is_converted(book):
    started = []
    conversion.process_chapter(
        book, book["chapters"][0], fake_convert([]), fake_wrap([]), on_section=started.append
    )
    assert started == [1, 2, 3]
