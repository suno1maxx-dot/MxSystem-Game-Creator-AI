"""Pont HTTP vers un éditeur Unreal en cours d'exécution (Remote Control API).

Quand l'éditeur Unreal tourne avec le plugin **Remote Control API** activé, il
expose un serveur HTTP (par défaut `http://localhost:30010`). Ce client permet
d'**exécuter des actions dans l'éditeur à distance** — notamment lancer un script
Python qui construit le niveau.

Si Unreal n'est pas lancé, `available()` renvoie `False` et les appels lèvent une
erreur claire : la génération de scripts (`actions.py`) reste, elle, toujours
disponible et hors-ligne.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_HOST = os.environ.get("MXSYSTEM_UNREAL_HOST", "http://localhost:30010")

# Objet Python par défaut d'Unreal permettant d'exécuter une commande Python.
_PY_LIB = "/Script/PythonScriptPlugin.Default__PythonScriptLibrary"

_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class BridgeError(RuntimeError):
    pass


class BridgeUnavailable(BridgeError):
    pass


class UnrealBridge:
    def __init__(self, host: str = DEFAULT_HOST, timeout: float = 30.0) -> None:
        self.host = host.rstrip("/")
        self.timeout = timeout

    def available(self) -> bool:
        try:
            req = urllib.request.Request(f"{self.host}/remote/info", method="GET")
            with _OPENER.open(req, timeout=4) as resp:
                return resp.status == 200
        except Exception:
            return False

    def _call(self, object_path: str, function_name: str, parameters: dict) -> dict:
        if not self.available():
            raise BridgeUnavailable(
                f"Éditeur Unreal injoignable sur {self.host}. Lance Unreal avec le "
                f"plugin « Remote Control API » activé."
            )
        payload = {
            "objectPath": object_path,
            "functionName": function_name,
            "parameters": parameters,
            "generateTransaction": True,
        }
        req = urllib.request.Request(
            f"{self.host}/remote/object/call",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="PUT",
        )
        try:
            with _OPENER.open(req, timeout=self.timeout) as resp:
                body = resp.read().decode("utf-8")
                return json.loads(body) if body else {}
        except urllib.error.HTTPError as exc:  # pragma: no cover - réseau
            raise BridgeError(f"Erreur Unreal {exc.code} : {exc.read().decode('utf-8', 'ignore')}") from exc
        except urllib.error.URLError as exc:  # pragma: no cover - réseau
            raise BridgeError(f"Appel Unreal échoué : {exc}") from exc

    def run_python(self, command: str) -> dict:
        """Exécute une commande Python dans l'éditeur Unreal distant."""
        return self._call(_PY_LIB, "ExecutePythonCommand", {"PythonCommand": command})

    def run_script_file(self, path) -> dict:
        """Demande à l'éditeur Unreal d'exécuter un fichier .py par son chemin.

        Le fichier doit être accessible depuis la machine où tourne Unreal
        (généralement la même). Plus robuste que d'embarquer le code source.
        """
        abspath = str(Path(path).resolve())
        return self.run_python(f"exec(open(r'{abspath}').read())")

    def scan_assets(self, out_json: str = "mx_assets.json") -> list:
        """Interroge l'Asset Registry de l'éditeur (classe les Blueprints).

        Exécute un script `unreal` qui écrit l'inventaire des assets en JSON,
        puis relit ce fichier. Nécessite un éditeur Unreal ouvert.
        """
        from .introspect import asset_registry_script

        out_path = Path(out_json).resolve()
        self.run_python(asset_registry_script(str(out_path)))
        if out_path.exists():
            return json.loads(out_path.read_text(encoding="utf-8"))
        return []
