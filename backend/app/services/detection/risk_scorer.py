import math
from datetime import datetime

SEVERITY_WEIGHTS = {
    "info":     1.0,
    "low":      2.5,
    "medium":   5.0,
    "high":     7.5,
    "critical": 10.0,
}

KILL_CHAIN_STAGE_WEIGHTS = {
    "Reconnaissance":        1,
    "Weaponization":         2,
    "Delivery":              3,
    "Exploitation":          4,
    "Installation":          5,
    "Command & Control":     6,
    "Actions on Objectives": 7,
}

def calculate_risk_score(
    severity: str,
    confidence: float,
    kill_chain_stage: str | None,
    correlated_alerts: int = 0,
    hours_since_last: float = 0,
) -> float:
    w1, w2, w3, w4 = 0.40, 0.25, 0.25, 0.10

    severity_score = SEVERITY_WEIGHTS.get(severity, 1.0)
    stage_num = KILL_CHAIN_STAGE_WEIGHTS.get(kill_chain_stage, 1) if kill_chain_stage else 1
    stage_multiplier = stage_num / 7.0
    correlation_bonus = min(0.3 * correlated_alerts, 3.0)

    raw = (
        w1 * severity_score +
        w2 * confidence * 10 +
        w3 * stage_multiplier * 10 +
        w4 * correlation_bonus * 10
    )

    # Normalize to 0–100
    normalized = min((raw / 15.0) * 100, 100)

    # Decay: score fades if no recent activity
    if hours_since_last > 0:
        decay = math.exp(-0.1 * hours_since_last)
        normalized *= decay

    return round(normalized, 2)


def get_risk_level(score: float) -> str:
    if score >= 76:
        return "critical"
    elif score >= 51:
        return "high"
    elif score >= 26:
        return "medium"
    return "low"