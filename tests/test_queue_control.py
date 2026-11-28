from booklab import conversion, jobs, library, queue_control


def phase(book):
    return jobs.report(book)["chapters"][0]["phase"]


def test_pausing_a_queued_chapter_keeps_it_out_of_the_queue(book, queued_items):
    jobs.enqueue(book)
    queue_control.pause(book, 1)
    assert phase(book) == "paused"
    assert 1 not in jobs.state_of(book["id"])["queued"]


def test_a_paused_chapter_survives_a_restart(book, queued_items):
    jobs.enqueue(book)
    queue_control.pause(book, 1)
    assert library.load(book["id"])["chapters"][0]["paused"] is True


def test_processing_the_selection_again_leaves_paused_chapters_alone(book, queued_items):
    jobs.enqueue(book)
    queue_control.pause(book, 1)
    jobs.enqueue(book)
    assert len(queued_items) == 1


def test_resuming_puts_the_chapter_back_in_the_queue(book, queued_items):
    jobs.enqueue(book)
    queue_control.pause(book, 1)
    queue_control.resume(book, 1)
    assert phase(book) == "queued"
    assert len(queued_items) == 2


def test_removing_takes_a_chapter_out_without_pausing_it(book, queued_items):
    jobs.enqueue(book)
    queue_control.remove(book, 1)
    assert phase(book) == "idle"


def test_a_chapter_that_is_not_in_the_queue_cannot_be_paused(book):
    queue_control.pause(book, 1)
    assert phase(book) == "idle"


def test_a_running_chapter_stops_when_it_is_paused(book, monkeypatch):
    stops = []

    def fake_process(book, chapter, **options):
        queue_control.pause(book, 1)
        stops.append(not options["keep_going"]())

    monkeypatch.setattr(conversion, "process_chapter", fake_process)
    state = jobs.state_of(book["id"])
    state["queued"].add(1)
    jobs._run(book["id"], 1, state)
    assert stops == [True]
    assert phase(library.load(book["id"])) == "paused"
