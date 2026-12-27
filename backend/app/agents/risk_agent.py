
def assess(findings: list[dict], evidence: list[dict], input_type: str) -> dict:
    """
    Calculate risk score and confidence using available indicators.

    Confidence represents the strength and completeness of the
    available analysis, not the probability that content is fake.
    """

    score = 0
    detected = set()

    url_finding = next(
        (f for f in findings if f.get("agent") == "URL Analysis Agent"),
        None
    )

    # Confirmed Safe Browsing threat match
    if url_finding and url_finding.get("reputation") == "match":
        return {
            "risk_level": "HIGH_RISK",
            "risk_score": 100,
            "confidence": 99,
            "explanation": (
                "Google Safe Browsing returned a threat match. "
                "Avoid opening this URL."
            )
        }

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

    # URL structure indicators
    if url_finding:
        url_signals = url_finding.get("signals", [])
        score += min(len(url_signals) * 10, 30)

    score = min(score, 100)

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

    # Determine risk level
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

    # Calculate confidence based on analysis coverage and evidence
    completed_agents = len({
        f.get("agent")
        for f in findings
        if f.get("agent")
    })

    evidence_count = len(evidence)

    confidence = (
        30
        + min(completed_agents, 6) * 8
        + min(evidence_count, 8) * 5
    )

    confidence = min(confidence, 95)

    if evidence_count == 0:
        confidence = min(confidence, 50)

    if level == "NEEDS_MORE_EVIDENCE":
        confidence = min(confidence, 40)

    if (
        input_type == "url"
        and url_finding
        and url_finding.get("reputation") == "no_match"
    ):
        confidence = min(confidence, 60)
    return {
        "risk_level": level,
        "risk_score": score,
        "confidence": confidence,
        "explanation": explanation,
    }
