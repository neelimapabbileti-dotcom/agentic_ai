
def build_report(state: dict) -> dict:
    """
    Generate the final verification report using
    risk assessment, agent findings, and available evidence.
    """

    risk = state.get("risk")

    if not isinstance(risk, dict):
        raise ValueError("Risk analysis data is missing.")

    level = risk.get("risk_level", "UNKNOWN")

    # Recommended actions based on risk level
    steps = {
        "HIGH_RISK": [
            "Do not enter passwords, verification codes, or payment information.",
            "Do not click suspicious links or download unknown attachments.",
            "Verify the sender using an independent contact method.",
            "If credentials were shared, change your password immediately."
        ],
        "MEDIUM_RISK": [
            "Pause before clicking links or sharing personal information.",
            "Check claims using independent, reputable sources.",
            "Verify the sender separately.",
            "Avoid making payments until the information is confirmed."
        ],
        "LOW_RISK": [
            "No major risk indicators were identified by the available checks.",
            "This result does not guarantee that the content is safe.",
            "Check the destination before sharing personal information.",
            "Use official websites for sensitive actions."
        ],
        "NEEDS_MORE_EVIDENCE": [
            "There is not enough reliable evidence to determine the content's credibility.",
            "Verify the claims using multiple independent sources.",
            "Check the sender and destination independently.",
            "Avoid sharing sensitive information until verified."
        ],
        "UNKNOWN": [
            "The risk level could not be determined.",
            "Verify the content using multiple reliable sources.",
            "Avoid sharing sensitive information until verified."
        ]
    }

    findings = state.get("findings", [])
    evidence = state.get("evidence", [])

    if not isinstance(findings, list):
        findings = []

    if not isinstance(evidence, list):
        evidence = []

    explanation = risk.get(
        "explanation",
        "Risk assessment explanation is unavailable."
    )

    confidence = risk.get("confidence", 0)

    # Generate a meaningful overall summary
    summary = (
        f"Verification completed. Overall risk level: {level}. "
        f"{explanation}"
    )

    return {
        "risk_level": level,
        "confidence": confidence,
        "explanation": explanation,
        "summary": summary,
        "findings": findings,
        "evidence": evidence,
        "next_steps": steps.get(level, steps["UNKNOWN"]),
        "demo_mode": state.get("demo_mode", True)
    }
