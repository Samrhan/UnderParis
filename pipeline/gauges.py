"""Access to the Estimator's gauge table (data/interim/estimator/gauges.yaml)."""
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


@lru_cache
def table() -> dict:
    g = yaml.safe_load((ROOT / "data/interim/estimator/gauges.yaml").read_text())
    g = g if isinstance(g, list) else g["gauges"]
    return {r["id"]: r for r in g}


def G(id: str) -> float:
    return float(table()[id]["value_type"])


def S(id: str) -> float:
    return float(table()[id]["sigma"])


def rule(id: str) -> str:
    """Rule label to write in z_values.regle."""
    r = table()[id]
    return f"gabarit:{id} ({r['status']})"


def key_line(line: str) -> str:
    """'M3bis' -> 'm3b', 'RER A' -> 'rer_a'."""
    l = line.lower().replace(" ", "_")
    return l.replace("bis", "b")


def slope_max(line: str) -> float:
    """Maximum allowed slope (dimensionless) for a line."""
    k = f"pente_max_{key_line(line)}"
    t = table()
    if k in t:
        return float(t[k]["value_type"]) / 1000
    return (G("pente_rer_max_normale") if line.startswith("RER") else G("pente_metro_max_cahier_des_charges")) / 1000
