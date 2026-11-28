from booklab import jobs, paths


def test_the_report_shows_queued_and_finished_chapters(book, queued_items):
    assert jobs.report(book)["chapters"] == [{"n": 1, "done": 0, "total": 3, "phase": "idle"}]
    jobs.enqueue(book)
    assert jobs.report(book)["chapters"][0]["phase"] == "queued"


def test_regenerating_queues_only_that_chapter(book, queued_items):
    paths.write_text(paths.section(book["id"], 1, 1), "## Vieja")
    paths.remove_chapter_files(book["id"], 1)
    jobs.enqueue(book, only=1)
    assert queued_items == [(book["id"], 1)]
    assert not paths.section(book["id"], 1, 1).exists()


def test_a_chapter_is_queued_only_once(book, queued_items):
    jobs.enqueue(book)
    jobs.enqueue(book)
    assert queued_items == [(book["id"], 1)]


def test_the_running_chapter_and_its_section_are_reported(book):
    jobs.state_of(book["id"])["current"] = {"chapter": 1, "section": 2}
    report = jobs.report(book)
    assert report["chapters"][0]["phase"] == "running"
    assert report["current"] == {"chapter": 1, "section": 2}
