
def assess(findings: list[dict], evidence: list[dict], input_type: str) -> dict:
    """
    Calculate risk using weighted indicators.
    Heuristic indicators are not proof of malicious activity.
    """

    score = 0
    detected = set()

    # A confirmed Safe Browsing threat match is the strongest signal.
    url_finding = next(
        (f for f in findings if f.get("agent") == "URL Analysis Agent"),
        None
    )

    if url_finding and url_finding.get("reputation") == "match":
        return {
            "risk_level": "HIGH_RISK",
            "risk_score": 100,
            "confidence": None,
            "explanation": (
                "Google Safe Browsing returned a threat match. "
                "Avoid opening this URL."
            )
        }

    # Different indicators receive different weights.
    weights = {
        "Sensitive Information Sharing": 35,
        "Sensitive information request": 35,
        "OTP Request": 30,
        "Password Request": 30,
        "Account Suspension Threat": 20,
        "Urgency Pressure": 15,
        "Urgency or pressure": 15,
        "Payment Request": 20,
        "Suspicious payment method": 20,
        "Advance payment request": 20,
        "Suspicious Link Request": 15,
        "Link clicking request": 10,
        "Account verification request": 10,
        "Prize or Lottery Scam Indicator": 15,
        "Prize or lottery claim": 15,
        "Authority Impersonation Indicator": 10,
        "Viral sharing claim": 10,
        "Unusually strong guarantee": 15,
    }

    for finding in findings:
        for signal in finding.get("signals", []):
            if signal not in detected:
                detected.add(signal)
                score += weights.get(signal, 5)

    # Additional URL structure indicators.
    if url_finding:
        url_signals = url_finding.get("signals", [])
        score += min(len(url_signals) * 10, 30)

    score = min(score, 100)

    # A combination of credential theft and pressure is particularly serious.
    sensitive_request = bool(
        detected.intersection({
            "OTP Request",
            "Password Request",
            "Sensitive Information Sharing",
            "Sensitive information request"
        })
    )

    pressure = bool(
        detected.intersection({
            "Urgency Pressure",
            "Urgency or pressure",
            "Account Suspension Threat"
        })
    )

    if sensitive_request and pressure:
        score = max(score, 65)

    if score >= 60:
        level = "HIGH_RISK"
        explanation = (
            "Multiple significant risk indicators were detected. "
            "The combination suggests a potentially dangerous message "
            "or URL. Do not share sensitive information until independently verified."
        )

    elif score >= 25:
        level = "MEDIUM_RISK"
        explanation = (
            "Several caution indicators were detected. "
            "Verify the sender, claims and destination independently "
            "before taking action."
        )

    elif score > 0:
        level = "LOW_RISK"
        explanation = (
            "A limited number of caution indicators were detected. "
            "This does not prove the content is safe or genuine."
        )

    elif (
        input_type == "url"
        and url_finding
        and url_finding.get("reputation") == "no_match"
    ):
        level = "LOW_RISK"
        explanation = (
            "No known threat match was returned by the configured "
            "reputation check. This does not guarantee that the URL is safe."
        )

    else:
        level = "NEEDS_MORE_EVIDENCE"
        explanation = (
            "The available checks did not identify enough evidence "
            "to determine the risk reliably. Further independent verification is needed."
        )

   
    return {
    "risk_level": level,
    "risk_score": score,
    "confidence": None,
    "explanation": explanation,
}
