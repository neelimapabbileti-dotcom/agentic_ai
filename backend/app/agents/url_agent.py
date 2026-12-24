import ipaddress
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import json


SUSPICIOUS_HOSTS = ("bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly")
SUSPICIOUS_TERMS = ("login", "verify", "secure", "wallet", "update", "account", "gift")


def _google_safe_browsing(url: str) -> tuple[list[dict], str | None]:
    key = os.getenv("GOOGLE_SAFE_BROWSING_API_KEY", "").strip()
    if not key:
        return [], None
    endpoint = "https://safebrowsing.googleapis.com/v4/threatMatches:find?key=" + urllib.parse.quote(key, safe="")
    body = json.dumps({
        "client": {"clientId": "verity-content-check", "clientVersion": "1.0"},
        "threatInfo": {
            "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE", "POTENTIALLY_HARMFUL_APPLICATION"],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [{"url": url}],
        },
    }).encode()
    request = urllib.request.Request(endpoint, data=body, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            payload = json.loads(response.read(100_000))
        matches = payload.get("matches", [])
        evidence = [{
            "title": f"Google Safe Browsing: {match.get('threatType', 'threat match')}",
            "source": "Google Safe Browsing API",
            "url": "https://developers.google.com/safe-browsing/v4/lookup-api",
        } for match in matches]
        return evidence, "match" if matches else "no_match"
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return [], f"unavailable: {type(exc).__name__}"


def analyze_url(value: str) -> dict:
    parsed = urllib.parse.urlsplit(value.strip())
    if parsed.scheme.lower() not in ("http", "https") or not parsed.hostname:
        raise ValueError("URL must use http:// or https:// and include a hostname")
    host = parsed.hostname.lower().rstrip(".")
    try:
        address = ipaddress.ip_address(host.strip("[]"))
        private_ip = not address.is_global
    except ValueError:
        private_ip = False

    signals = []
    if parsed.username or parsed.password:
        signals.append("URL contains user-information before the hostname")
    if host.startswith("xn--") or ".xn--" in host:
        signals.append("Hostname contains an internationalized (punycode) label")
    if private_ip:
        signals.append("Hostname resolves syntactically to a non-public IP address")
    if host in SUSPICIOUS_HOSTS:
        signals.append("URL uses a common link-shortening domain, obscuring the final destination")
    if re.search(r"https?://\d{1,3}(?:\.\d{1,3}){3}", value, re.I):
        signals.append("URL uses an IP address instead of a recognizable hostname")
    if sum(1 for term in SUSPICIOUS_TERMS if term in host) >= 2:
        signals.append("Hostname contains multiple account or verification-related terms")
    if len(host) > 55 or host.count("-") >= 4:
        signals.append("Hostname has unusual length or separator patterns")

    evidence, reputation = _google_safe_browsing(value)
    return {
        "agent": "URL Analysis Agent",
        "status": "complete" if reputation in (None, "match", "no_match") else "provider unavailable",
        "level": "high" if reputation == "match" else "warning" if signals else "neutral",
        "summary": (
            "Google Safe Browsing returned a threat match for this URL."
            if reputation == "match"
            else "Google Safe Browsing returned no known match; this is not proof the URL is safe."
            if reputation == "no_match"
            else "URL structure reviewed without opening or crawling the submitted website."
        ),
        "signals": signals,
        "reputation": reputation,
        "evidence": evidence,
        "demo": reputation is None or reputation.startswith("unavailable"),
        "hostname": host,
    }
