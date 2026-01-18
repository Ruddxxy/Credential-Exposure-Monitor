"""Risk level classification utilities."""

# Risk thresholds
LOW_THRESHOLD = 0.3
HIGH_THRESHOLD = 0.7


def get_risk_level(risk_score: float) -> str:
    """
    Returns the risk level as a string based on the risk score.

    Args:
        risk_score: Float between 0.0 and 1.0

    Returns:
        "LOW", "MEDIUM", or "CRITICAL"
    """
    if risk_score > HIGH_THRESHOLD:
        return "CRITICAL"
    if risk_score > LOW_THRESHOLD:
        return "MEDIUM"
    return "LOW"


def get_risk_color(risk_score: float) -> str:
    """
    Returns a color string based on the risk score.

    Args:
        risk_score: Float between 0.0 and 1.0

    Returns:
        Color name: "green", "orange", or "darkred"
    """
    if risk_score > HIGH_THRESHOLD:
        return "darkred"
    if risk_score > LOW_THRESHOLD:
        return "orange"
    return "green"


def is_critical(risk_score: float) -> bool:
    """
    Returns True if the risk score indicates critical level.

    Args:
        risk_score: Float between 0.0 and 1.0

    Returns:
        True if risk is critical (>0.7)
    """
    return risk_score > HIGH_THRESHOLD
