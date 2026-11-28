import pymupdf
from conftest import build_pdf

from booklab import text


def extract_from(tmp_path, pages, write):
    source = tmp_path / "source.pdf"
    source.write_bytes(build_pdf(pages, write=write))
    return text.extract(source, 1, pages)


def write_with_header_and_page_number(page, number):
    page.insert_text((72, 40), f"Learn C · Chapter 3 · {number}", fontname="helv", fontsize=9)
    page.insert_text((72, 100), f"Body text of page {number}.", fontname="helv", fontsize=11)
    page.insert_text((300, 800), str(number), fontname="helv", fontsize=9)


def write_code(page, number):
    page.insert_text((72, 100), "A first program:", fontname="helv", fontsize=11)
    for row, (column, line) in enumerate([(0, "int main(void) {"), (4, "return 0;"), (0, "}")]):
        page.insert_text((72 + column * 6, 130 + row * 14), line, fontname="cour", fontsize=10)


def write_hyphenated(page, number):
    page.insert_text((72, 100), "Dynamic memo-", fontname="helv", fontsize=11)
    page.insert_text((72, 114), "ry lives on the heap.", fontname="helv", fontsize=11)


def write_figure(page, number):
    pixels = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 8, 8), False)
    page.insert_image(pymupdf.Rect(72, 72, 172, 172), stream=pixels.tobytes("png"))


def test_running_headers_and_page_numbers_are_removed(tmp_path):
    result = extract_from(tmp_path, 4, write_with_header_and_page_number)
    assert result == "\n".join(f"Body text of page {n}." for n in range(1, 5))


def test_code_is_fenced_and_keeps_its_indentation(tmp_path):
    result = extract_from(tmp_path, 1, write_code)
    assert result == "A first program:\n\n```\nint main(void) {\n    return 0;\n}\n```"


def test_words_split_across_lines_are_joined(tmp_path):
    assert extract_from(tmp_path, 1, write_hyphenated) == "Dynamic memory lives on the heap."


def test_figures_become_page_references(tmp_path):
    assert extract_from(tmp_path, 1, write_figure) == "[Figura en pág. 1]"
