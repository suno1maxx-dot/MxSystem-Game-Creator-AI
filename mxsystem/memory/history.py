"""Historique des modifications avec annulation (undo) et rétablissement (redo).

Chaque « snapshot » capture le contenu texte des fichiers du projet (hors
`.mxsystem/`). On peut revenir en arrière et re-avancer, à la manière d'un
undo/redo d'éditeur. Stockage : `<root>/.mxsystem/history/`.

Limite assumée (v0.1) : ne suit que les fichiers texte ; le rétablissement
réécrit les fichiers du snapshot mais ne supprime pas les fichiers créés après.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

_SKIP_DIRS = {".mxsystem", ".git", "__pycache__", ".godot", ".import",
              "Library", "Temp", "Binaries", "Intermediate", "Saved"}


@dataclass
class Snapshot:
    index: int
    label: str
    ts: float
    files: int


def _iter_text_files(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in _SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        try:
            yield path, path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue  # on ignore le binaire


class History:
    """Journal de snapshots avec undo/redo pour un projet."""

    def __init__(self, root) -> None:
        self.root = Path(root)
        self.dir = self.root / ".mxsystem" / "history"

    # -- État interne -------------------------------------------------- #

    def _meta_path(self) -> Path:
        return self.dir / "index.json"

    def _load_meta(self) -> dict:
        p = self._meta_path()
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
        return {"head": -1, "snapshots": []}

    def _save_meta(self, meta: dict) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        self._meta_path().write_text(json.dumps(meta, indent=2, ensure_ascii=False),
                                     encoding="utf-8")

    def _snap_path(self, index: int) -> Path:
        return self.dir / f"snap_{index:04d}.json"

    # -- API ----------------------------------------------------------- #

    def snapshot(self, label: str = "") -> int:
        """Capture l'état courant. Repart de HEAD (efface les redos en avant)."""
        meta = self._load_meta()
        head = meta["head"]
        # On tronque toute branche « future » (comportement classique d'undo).
        meta["snapshots"] = meta["snapshots"][: head + 1]
        for stale in self.dir.glob("snap_*.json"):
            if int(stale.stem.split("_")[1]) > head:
                stale.unlink()

        index = head + 1
        files: Dict[str, str] = {
            str(p.relative_to(self.root)): content
            for p, content in _iter_text_files(self.root)
        }
        self.dir.mkdir(parents=True, exist_ok=True)
        self._snap_path(index).write_text(
            json.dumps(files, ensure_ascii=False), encoding="utf-8")
        meta["snapshots"].append({"index": index, "label": label or f"snapshot {index}",
                                  "ts": time.time(), "files": len(files)})
        meta["head"] = index
        self._save_meta(meta)
        return index

    def _restore(self, index: int) -> None:
        files = json.loads(self._snap_path(index).read_text(encoding="utf-8"))
        for rel, content in files.items():
            dest = self.root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")

    def undo(self) -> Optional[int]:
        """Revient au snapshot précédent. Renvoie le nouvel index, ou None."""
        meta = self._load_meta()
        if meta["head"] <= 0:
            return None
        meta["head"] -= 1
        self._restore(meta["head"])
        self._save_meta(meta)
        return meta["head"]

    def redo(self) -> Optional[int]:
        """Ré-avance d'un snapshot. Renvoie le nouvel index, ou None."""
        meta = self._load_meta()
        if meta["head"] + 1 >= len(meta["snapshots"]):
            return None
        meta["head"] += 1
        self._restore(meta["head"])
        self._save_meta(meta)
        return meta["head"]

    def log(self) -> List[Snapshot]:
        meta = self._load_meta()
        head = meta["head"]
        out = []
        for s in meta["snapshots"]:
            out.append(Snapshot(index=s["index"], label=s["label"],
                                ts=s["ts"], files=s["files"]))
        return out

    def head(self) -> int:
        return self._load_meta()["head"]
