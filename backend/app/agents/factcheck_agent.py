
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request


def extract_claim(text: str) -> str | None:
    """Extract a sentence that appears to contain a factual claim."""

    sentences = re.split(r"(?<=[.!?])\s+", text.strip())

    claim_pattern = re.compile(
        r"\b(is|are|was|were|will|can|causes?|cures?|"
        r"proves?|shows?|has|have|announced|confirmed|"
        r"reported|discovered|found)\b",
        re.IGNORECASE
    )

    candidates = [
        sentence.strip()
        for sentence in sentences
        if len(sentence.strip()) >= 20
        and claim_pattern.search(sentence)
    ]

    if not candidates:
        return None

    # Select the first sentence containing a potential factual claim.
    return candidates[0][:500]


def _empty_result(summary: str, status: str) -> dict:
    return {
        "agent": "Fact-Checking Agent",
        "status": status,
        "level": "neutral",
        "summary": summary,
        "signals": [],
        "evidence": [],
        "claim_checked": None,
        "demo": True
    }


def check_claim(text: str | None) -> dict:

    if not text or not text.strip():
        return _empty_result(
            "No content was provided for fact-checking.",
            "needs evidence"
        )

    claim = extract_claim(text)

    if not claim:
        return _empty_result(
            "No clear factual claim could be extracted from the submitted content. "
            "A factual conclusion cannot be made.",
            "needs evidence"
        )

    key = os.getenv("GOOGLE_FACT_CHECK_API_KEY", "").strip()

    if not key:
        result = _empty_result(
            "A potential factual claim was identified, but the Google Fact Check "
            "API key is not configured. The claim remains unverified.",
            "needs evidence"
        )
        result["claim_checked"] = claim
        return result

    params = urllib.parse.urlencode({
        "query": claim,
        "key": key,
        "pageSize": 5
    })

    url = (
        "https://factchecktools.googleapis.com/"
        f"v1alpha1/claims:search?{params}"
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "DigitalContentVerificationSystem/1.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=7) as response:
            payload = json.loads(response.read(150000))

    except urllib.error.HTTPError as exc:
        result = _empty_result(
            f"Google Fact Check API returned HTTP {exc.code}. "
            "The claim remains unverified.",
            "provider unavailable"
        )
        result["claim_checked"] = claim
        return result

    except (
        urllib.error.URLError,
        TimeoutError,
        json.JSONDecodeError
    ):
        result = _empty_result(
            "The configured fact-checking service could not be reached. "
            "The claim remains unverified.",
            "provider unavailable"
        )
        result["claim_checked"] = claim
        return result

    evidence = []

    for item in payload.get("claims", []):

        for review in item.get("claimReview", []):

            review_url = review.get("url", "")

            if not review_url.startswith(("https://", "http://")):
                continue

            publisher = review.get("publisher", {})

            evidence.append({
                "title": review.get("title", "Fact-check review"),
                "source": publisher.get(
                    "name", "Unknown publisher"
                ),
                "url": review_url,
                "rating": review.get("textualRating"),
                "review_date": review.get("reviewDate"),
                "matched_claim": item.get("text", "")
            })

    if evidence:
        summary = (
            f"Identified a potential factual claim and found "
            f"{len(evidence)} related fact-check review(s). "
            "Review the publisher's rating and original source. "
            "A related review does not automatically prove that "
            "the submitted claim has the same meaning or context."
        )

        status = "sources found"

    else:
        summary = (
            "The factual claim was identified and submitted to the "
            "configured Google Fact Check API, but no related reviews "
            "were returned. This does not establish that the claim is true."
        )

        status = "no matching review found"

    return {
        "agent": "Fact-Checking Agent",
        "status": status,
        "level": "neutral",
        "summary": summary,
        "signals": [],
        "claim_checked": claim,
        "evidence": evidence,
        "demo": False
    }
