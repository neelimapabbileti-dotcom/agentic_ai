
from typing import TypedDict, Annotated
import operator

try:
    from langgraph.graph import END, START, StateGraph
except ImportError:
    END = START = StateGraph = None

from app.agents.content_agent import analyze_content
from app.agents.factcheck_agent import check_claim
from app.agents.phishing_agent import analyze_phishing
from app.agents.report_agent import build_report
from app.agents.risk_agent import assess
from app.agents.url_agent import analyze_url


class VerificationState(TypedDict, total=False):
    input: str
    input_type: str
    content: str
    findings: Annotated[list[dict], operator.add]
    evidence: Annotated[list[dict], operator.add]
    risk: dict
    report: dict
    demo_mode: bool


# --------------------------------------------------
# CHECK DEMO MODE
# --------------------------------------------------

def _is_demo(findings: list[dict]) -> bool:
    return not any(
        finding.get("demo") is False
        for finding in findings
    )


# --------------------------------------------------
# 1. CONTENT ANALYSIS AGENT
# --------------------------------------------------

def _content(state: VerificationState):

    if state["input_type"] != "content":
        finding = {
            "agent": "Content Analysis Agent",
            "status": "not applicable",
            "level": "neutral",
            "summary": "URL input; content analysis was not applicable.",
            "signals": [],
            "demo": True
        }

    else:
        finding = analyze_content(state["input"])

    return {
        "findings": [finding],
        "content": (
            state["input"]
            if state["input_type"] == "content"
            else ""
        )
    }


# --------------------------------------------------
# 2. URL ANALYSIS AGENT
# --------------------------------------------------

def _url(state: VerificationState):

    if state["input_type"] != "url":

        finding = {
            "agent": "URL Analysis Agent",
            "status": "not applicable",
            "level": "neutral",
            "summary": "Content input; URL analysis was not applicable.",
            "signals": [],
            "demo": True
        }

        return {
            "findings": [finding]
        }

    finding = analyze_url(state["input"])

    return {
        "findings": [finding],
        "evidence": finding.get("evidence", [])
    }


# --------------------------------------------------
# 3. PHISHING DETECTION AGENT
# --------------------------------------------------

def _phishing(state: VerificationState):

    finding = analyze_phishing(state["input"])

    return {
        "findings": [finding]
    }


# --------------------------------------------------
# 4. FACT-CHECKING AGENT
# --------------------------------------------------

def _factcheck(state: VerificationState):

    if state["input_type"] != "content":

        finding = {
            "agent": "Fact-Checking Agent",
            "status": "not applicable",
            "level": "neutral",
            "summary": "URL input; no claim was submitted for fact-checking.",
            "signals": [],
            "evidence": [],
            "demo": True
        }

    else:
        finding = check_claim(state["input"])

    return {
        "findings": [finding],
        "evidence": finding.get("evidence", [])
    }


# --------------------------------------------------
# 5. RISK ASSESSMENT AGENT
# --------------------------------------------------

def _risk(state: VerificationState):

    risk = assess(
        state["findings"],
        state.get("evidence", []),
        state["input_type"]
    )

    finding = {
        "agent": "Risk Assessment Agent",
        "status": "complete",
        "level": (
            "warning"
            if risk.get("risk_level") in (
                "HIGH_RISK",
                "MEDIUM_RISK"
            )
            else "neutral"
        ),
        "summary": risk.get(
            "explanation",
            "Risk assessment completed."
        ),
        "signals": [],
        "demo": _is_demo(state["findings"])
    }

    return {
        "risk": risk,
        "findings": [finding]
    }


# --------------------------------------------------
# 6. REPORT GENERATION AGENT
# --------------------------------------------------

def _report(state: VerificationState):

    demo_mode = _is_demo(state["findings"])

    risk = state.get("risk", {})

    risk_level = risk.get(
        "risk_level",
        "UNKNOWN"
    )

    explanation = risk.get(
        "explanation",
        "Risk assessment explanation is unavailable."
    )

    # Dynamic report summary
    report_finding = {
        "agent": "Report Generation Agent",
        "status": "complete",
        "level": "neutral",
        "summary": (
            f"Verification report generated successfully. "
            f"Overall risk level: {risk_level}. "
            f"{explanation}"
        ),
        "signals": [],
        "demo": demo_mode
    }

    # Include all agent findings in final report
    final_findings = [
        *state.get("findings", []),
        report_finding
    ]

    final_state = {
        **state,
        "findings": final_findings,
        "demo_mode": demo_mode
    }

    # Generate final report
    report = build_report(final_state)

    return {
        "report": report
    }


# --------------------------------------------------
# BUILD LANGGRAPH WORKFLOW
# --------------------------------------------------

def _build_graph():

    if StateGraph is None:
        return None

    graph = StateGraph(VerificationState)

    graph.add_node("content_analysis", _content)
    graph.add_node("url_analysis", _url)
    graph.add_node("phishing_detection", _phishing)
    graph.add_node("fact_checking", _factcheck)
    graph.add_node("risk_assessment", _risk)
    graph.add_node("report_generation", _report)

    # Start four independent agents
    graph.add_edge(START, "content_analysis")
    graph.add_edge(START, "url_analysis")
    graph.add_edge(START, "phishing_detection")
    graph.add_edge(START, "fact_checking")

    # Wait for all four agents before risk assessment
    graph.add_edge(
        [
            "content_analysis",
            "url_analysis",
            "phishing_detection",
            "fact_checking"
        ],
        "risk_assessment"
    )

    # Risk assessment to report generation
    graph.add_edge(
        "risk_assessment",
        "report_generation"
    )

    graph.add_edge(
        "report_generation",
        END
    )

    return graph.compile()


_workflow = _build_graph()


# --------------------------------------------------
# MAIN VERIFICATION FUNCTION
# --------------------------------------------------

def run_verification(value: str, input_type: str) -> dict:

    if input_type not in ("content", "url"):
        raise ValueError(
            "Input type must be either 'content' or 'url'."
        )

    if not isinstance(value, str) or not value.strip():
        raise ValueError(
            "Please provide content or a URL to analyze."
        )

    state: VerificationState = {
        "input": value.strip(),
        "input_type": input_type,
        "findings": [],
        "evidence": [],
        "demo_mode": True
    }

    # Use LangGraph workflow
    if _workflow is not None:

        result = _workflow.invoke(state)

        report = result.get("report")

        if not isinstance(report, dict):
            raise RuntimeError(
                "Report Generation Agent did not produce a valid report."
            )

        return report

    # --------------------------------------------------
    # SEQUENTIAL FALLBACK
    # --------------------------------------------------

    for agent_function in (
        _content,
        _url,
        _phishing,
        _factcheck,
        _risk
    ):

        update = agent_function(state)

        for key, value in update.items():

            if key in ("findings", "evidence"):
                state.setdefault(key, [])
                state[key].extend(value)

            else:
                state[key] = value

    report_update = _report(state)

    state.update(report_update)

    report = state.get("report")

    if not isinstance(report, dict):
        raise RuntimeError(
            "Report Generation Agent did not produce a valid report."
        )

    return report
