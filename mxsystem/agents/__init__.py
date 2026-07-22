"""Niveau 2 — Équipe d'agents IA spécialisés."""

from .base import Agent, AgentResult
from .blackboard import Blackboard, Post
from .roles import PHASE_ORDER, ROLES, Role, roster, team_for
from .team import AgentTeam

__all__ = [
    "Agent", "AgentResult", "Blackboard", "Post",
    "Role", "ROLES", "PHASE_ORDER", "roster", "team_for", "AgentTeam",
]
