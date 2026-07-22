"""Niveau 3 — Mode Autopilot : d'une phrase à un projet testé + rapport."""

from .checks import run_checks
from .fixer import AutoFixer, FixResult
from .report import BuildReport, CheckResult
from .tasks import Task, TaskGraph, build_task_graph
from .toolchains import Toolchain, detect_toolchain
from .pipeline import Autopilot

__all__ = [
    "Autopilot", "BuildReport", "CheckResult",
    "Task", "TaskGraph", "build_task_graph", "run_checks",
    "AutoFixer", "FixResult", "Toolchain", "detect_toolchain",
]
