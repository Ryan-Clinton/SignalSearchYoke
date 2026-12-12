"""Lessons written from a result the engine cut off are withheld, once, and no others."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from research_withhold_cut_lessons import cut_lessons  # noqa: E402


def row(hid, size):
    return {"id": hid, "outcome": "gap", "stages": {"clean": "x" * size}}


def lessons(hid, ok=True):
    return {"update_of": hid, "lessons": "...", "numbers_match": ok}


def test_only_lessons_from_a_cut_result():
    got = cut_lessons([row("long", 13000), lessons("long"), row("short", 9000), lessons("short"),
                       row("wrong", 13000), lessons("wrong", False), row("unasked", 13000)])
    assert list(got) == ["long"] and got["long"] > 13000


def test_withheld_once():
    assert not cut_lessons([row("long", 13000), lessons("long"), {"update_of": "long", "numbers_match": False}])


def test_judged_by_the_result_the_lessons_were_written_from():
    assert not cut_lessons([row("a", 100), lessons("a"), row("a", 13000)])
    assert list(cut_lessons([row("a", 13000), lessons("a"), row("a", 100)])) == ["a"]
