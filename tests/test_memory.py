"""Tests de la mémoire projet et de l'historique undo/redo."""

from mxsystem.core.spec import Engine, GameSpec
from mxsystem.memory import History, ProjectMemory


def test_memory_roundtrip(tmp_path):
    mem = ProjectMemory(tmp_path)
    mem.set_spec(GameSpec(title="T", engine=Engine.UNITY))
    mem.record_decision("architect", "moteur", "unity", "demandé")
    mem.record_message("architect", "all", "structure prête")
    mem.save()

    loaded = ProjectMemory.load(tmp_path)
    assert loaded.spec["title"] == "T"
    assert loaded.decisions[0].choice == "unity"
    assert loaded.messages[0].content == "structure prête"
    assert "unity" in loaded.summary()


def test_history_undo_redo(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("v1")
    hist = History(tmp_path)
    hist.snapshot("s0")
    f.write_text("v2")
    hist.snapshot("s1")

    assert f.read_text() == "v2"
    assert hist.undo() == 0
    assert f.read_text() == "v1"
    assert hist.redo() == 1
    assert f.read_text() == "v2"
    assert len(hist.log()) == 2


def test_history_bounds(tmp_path):
    (tmp_path / "a.txt").write_text("v1")
    hist = History(tmp_path)
    hist.snapshot("s0")
    assert hist.undo() is None   # rien avant le premier
    assert hist.redo() is None   # rien après le dernier


def test_history_truncates_future_branch(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("v1")
    hist = History(tmp_path)
    hist.snapshot("s0")
    f.write_text("v2")
    hist.snapshot("s1")
    hist.undo()                  # retour à s0
    f.write_text("v3")
    hist.snapshot("s2")          # nouvelle branche : s1 est abandonné
    assert len(hist.log()) == 2
    assert hist.redo() is None
    assert f.read_text() == "v3"
