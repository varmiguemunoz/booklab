from booklab.tutor import search

STUDY = {
    "kind": "study",
    "chapter_title": "Capítulo 5: Punteros",
    "title": "Direcciones",
    "pages": [26, 27],
    "anchor": "c6-s1",
    "text": "Un puntero guarda una dirección.",
}


def test_what_ranks_high_in_several_queries_comes_first():
    rankings = [["a", "b", "c"], ["b", "c"], ["c", "b", "b"]]
    assert search.fuse(rankings) == ["b", "c", "a"]


def test_labels_say_where_a_passage_comes_from():
    assert search.label(STUDY) == "Capítulo 5: Punteros · Direcciones · p. 26–27 (tus notas)"
    original = {**STUDY, "kind": "pdf", "title": "", "pages": [40, 40]}
    assert search.label(original) == "Capítulo 5: Punteros · p. 40 (libro original)"


def test_the_model_reads_numbered_passages_and_the_reader_gets_links():
    assert search.context([STUDY]).startswith("[1] Capítulo 5: Punteros")
    assert "No se encontró" in search.context([])
    assert search.citation(STUDY)["anchor"] == "c6-s1"
