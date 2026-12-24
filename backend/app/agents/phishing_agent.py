
import re


PHISHING_PATTERNS = [
    {
        "name": "OTP Request",
        "pattern": r"\b(?:otp|one[- ]time password|one[- ]time code|verification code|2fa code)\b",
        "explanation": "The message mentions a one-time authentication code. Sharing such codes can expose an account."
    },
    {
        "name": "Password Request",
        "pattern": r"\b(?:password|login credentials|account credentials|passcode)\b",
        "explanation": "The message refers to confidential login information."
    },
    {
        "name": "Account Suspension Threat",
        "pattern": r"\b(?:account|bank account|access)\b.{0,60}\b(?:suspended|blocked|locked|closed|disabled)\b|\b(?:suspended|blocked|locked|closed|disabled)\b.{0,60}\b(?:account|access)\b",
        "explanation": "The message threatens account restriction or loss of access."
    },
    {
        "name": "Urgency Pressure",
        "pattern": r"\b(?:urgent(?:ly)?|immediately|act now|right away|within \d+ hours|final warning|today only)\b",
        "explanation": "The message uses urgency to pressure the reader into acting quickly."
    },
    {
        "name": "Payment Request",
        "pattern": r"\b(?:registration fee|processing fee|advance fee|gift card|wire transfer|crypto(?:currency)?|deposit|payment)\b",
        "explanation": "The message mentions a payment or transfer that may require independent verification."
    },
    {
        "name": "Prize or Lottery Scam Indicator",
        "pattern": r"\b(?:you have won|won a lottery|claim your prize|jackpot winner|prize money)\b",
        "explanation": "The message contains a prize or lottery claim that should be independently verified."
    },
    {
        "name": "Suspicious Link Request",
        "pattern": r"\b(?:click here|click this link|open this link|verify through this link|visit this link)\b",
        "explanation": "The message encourages the reader to open a link without establishing its trustworthiness."
    },
    {
        "name": "Authority Impersonation Indicator",
        "pattern": r"\b(?:bank officer|bank manager|government officer|IT support|customer care|CEO)\b",
        "explanation": "The message refers to an authority or organization. The sender's identity should be independently confirmed."
    },
    {
        "name": "Sensitive Information Sharing",
        "pattern": r"\b(?:share|send|provide|reveal|enter|reply with)\b.{0,40}\b(?:otp|password|pin|cvv|verification code|credentials)\b|\b(?:otp|password|pin|cvv|verification code|credentials)\b.{0,40}\b(?:share|send|provide|reveal|enter)\b",
        "explanation": "The message appears to request confidential authentication or payment information."
    },
]


def _extract_matches(text: str) -> list:
    results = []

    for item in PHISHING_PATTERNS:
        matches = re.finditer(
            item["pattern"],
            text,
            re.IGNORECASE
        )

        phrases = list(dict.fromkeys(
            match.group(0).strip()
            for match in matches
        ))

        if phrases:
            results.append({
                "type": item["name"],
                "matched_phrases": phrases,
                "explanation": item["explanation"]
            })

    return results


def analyze_phishing(text: str) -> dict:
    text = text.strip()

    detections = _extract_matches(text)

    signals = [
        item["type"]
        for item in detections
    ]

    matched_phrases = [
        phrase
        for item in detections
        for phrase in item["matched_phrases"]
    ]

    if detections:
        explanation = "; ".join(
            f"{item['type']}: {item['explanation']}"
            for item in detections
        )

        summary = (
            "Potential phishing indicators were detected: "
            + ", ".join(signals)
            + ". "
            + explanation
        )

        level = "warning"

    else:
        summary = (
            "No configured phishing indicators were detected "
            "in the submitted text. This does not guarantee that "
            "the message is genuine or safe."
        )

        level = "neutral"

    return {
        "agent": "Phishing Detection Agent",
        "status": "complete",
        "level": level,
        "summary": summary,
        "signals": signals,
        "details": detections,
        "detected_phrases": matched_phrases,
        "demo": True
    }
