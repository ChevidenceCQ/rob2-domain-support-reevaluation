"""Static RoB 2 signalling-question routing and answer-range rules."""

from typing import Dict, List, Optional

# Conditions that determine whether each signalling question is applicable.
ROB_SQ_ALGORITHM = {
    "D1": {
        "1.1": {"always_answer": True},
        "1.2": {"always_answer": True},
        "1.3": {"always_answer": True},
    },
    "D2_assignment": {
        "2.1": {"always_answer": True},
        "2.2": {"always_answer": True},
        "2.3": {
            "condition": "If Y/PY/NI to 2.1 or 2.2",
            "check": lambda answers: answers.get("2.1") in ["Y", "PY", "NI"]
            or answers.get("2.2") in ["Y", "PY", "NI"],
        },
        "2.4": {
            "condition": "If Y/PY to 2.3",
            "check": lambda answers: answers.get("2.3") in ["Y", "PY"],
        },
        "2.5": {
            "condition": "If Y/PY/NI to 2.4",
            "check": lambda answers: answers.get("2.4") in ["Y", "PY", "NI"],
        },
        "2.6": {"always_answer": True},
        "2.7": {
            "condition": "If N/PN/NI to 2.6",
            "check": lambda answers: answers.get("2.6") in ["N", "PN", "NI"],
        },
    },
    "D2_adherence": {
        "2.1": {"always_answer": True},
        "2.2": {"always_answer": True},
        "2.3": {
            "condition": "[If applicable] If Y/PY/NI to 2.1 or 2.2",
            "check": lambda answers: answers.get("2.1") in ["Y", "PY", "NI"]
            or answers.get("2.2") in ["Y", "PY", "NI"],
        },
        "2.4": {"condition": "[If applicable]", "check": lambda answers: True},
        "2.5": {"condition": "[If applicable]", "check": lambda answers: True},
        "2.6": {
            "condition": "If N/PN/NI to 2.3, or Y/PY/NI to 2.4 or 2.5",
            "check": lambda answers: (
                answers.get("2.3") in ["N", "PN", "NI"]
                or answers.get("2.4") in ["Y", "PY", "NI"]
                or answers.get("2.5") in ["Y", "PY", "NI"]
            ),
        },
    },
    "D3": {
        "3.1": {"always_answer": True},
        "3.2": {
            "condition": "If N/PN/NI to 3.1",
            "check": lambda answers: answers.get("3.1") in ["N", "PN", "NI"],
        },
        "3.3": {
            "condition": "If N/PN to 3.2",
            "check": lambda answers: answers.get("3.2") in ["N", "PN"],
        },
        "3.4": {
            "condition": "If Y/PY/NI to 3.3",
            "check": lambda answers: answers.get("3.3") in ["Y", "PY", "NI"],
        },
    },
    "D4": {
        "4.1": {"always_answer": True},
        "4.2": {"always_answer": True},
        "4.3": {
            "condition": "If N/PN/NI to 4.1 and 4.2",
            "check": lambda answers: (
                answers.get("4.1") in ["N", "PN", "NI"]
                and answers.get("4.2") in ["N", "PN", "NI"]
            ),
        },
        "4.4": {
            "condition": "If Y/PY/NI to 4.3 (skip if N/PN to 4.3)",
            "check": lambda answers: answers.get("4.3") in ["Y", "PY", "NI"],
        },
        "4.5": {
            "condition": "If Y/PY/NI to 4.4",
            "check": lambda answers: answers.get("4.4") in ["Y", "PY", "NI"],
        },
    },
    "D5": {
        "5.1": {"always_answer": True},
        "5.2": {"always_answer": True},
        "5.3": {"always_answer": True},
    },
}


# Permitted answer values for each signalling question.
# NC (Non-classifiable): DLRUs do not address this signalling question.
# NI (No Information): The paper explicitly states information is missing/not reported
SQ_ANSWER_RANGES = {
    "D1": {
        "1.1": ["Y", "PY", "PN", "N", "NI", "NC"],
        "1.2": ["Y", "PY", "PN", "N", "NI", "NC"],
        "1.3": ["Y", "PY", "PN", "N", "NI", "NC"],
    },
    "D2_assignment": {
        "2.1": ["Y", "PY", "PN", "N", "NI", "NC"],
        "2.2": ["Y", "PY", "PN", "N", "NI", "NC"],
        "2.3": ["Y", "PY", "PN", "N", "NI", "NC"],
        "2.4": ["Y", "PY", "PN", "N", "NI", "NC"],
        "2.5": ["Y", "PY", "PN", "N", "NI", "NC"],
        "2.6": ["Y", "PY", "PN", "N", "NI", "NC"],
        "2.7": ["Y", "PY", "PN", "N", "NI", "NC"],
    },
    "D2_adherence": {
        "2.1": ["Y", "PY", "PN", "N", "NI", "NC"],
        "2.2": ["Y", "PY", "PN", "N", "NI", "NC"],
        "2.3": ["Y", "PY", "PN", "N", "NI", "NC"],
        "2.4": ["Y", "PY", "PN", "N", "NI", "NC"],
        "2.5": ["Y", "PY", "PN", "N", "NI", "NC"],
        "2.6": ["Y", "PY", "PN", "N", "NI", "NC"],
    },
    "D3": {
        "3.1": ["Y", "PY", "PN", "N", "NI", "NC"],
        "3.2": ["Y", "PY", "PN", "N", "NC"],
        "3.3": ["Y", "PY", "PN", "N", "NI", "NC"],
        "3.4": ["Y", "PY", "PN", "N", "NI", "NC"],
    },
    "D4": {
        "4.1": ["Y", "PY", "PN", "N", "NI", "NC"],
        "4.2": ["Y", "PY", "PN", "N", "NI", "NC"],
        "4.3": ["Y", "PY", "PN", "N", "NI", "NC"],
        "4.4": ["Y", "PY", "PN", "N", "NI", "NC"],
        "4.5": ["Y", "PY", "PN", "N", "NI", "NC"],
    },
    "D5": {
        "5.1": ["Y", "PY", "PN", "N", "NI", "NC"],
        "5.2": ["Y", "PY", "PN", "N", "NI", "NC"],
        "5.3": ["Y", "PY", "PN", "N", "NI", "NC"],
    },
}


def get_domain_rule_key(domain_id: str, effect_measure: str = "assignment") -> str:
    """Return the rule key; Domain 2 depends on the effect measure."""
    return f"D2_{effect_measure}" if domain_id == "D2" else domain_id


def get_sq_rule(
    domain_id: str, sq_id: str, effect_measure: str = "assignment"
) -> Optional[Dict]:
    """Return the applicability rule for a signalling question."""
    rule_key = get_domain_rule_key(domain_id, effect_measure)
    return ROB_SQ_ALGORITHM.get(rule_key, {}).get(sq_id)


def get_sq_answer_range(
    domain_id: str, sq_id: str, effect_measure: str = "assignment"
) -> List[str]:
    """Return the permitted answers for a signalling question."""
    rule_key = get_domain_rule_key(domain_id, effect_measure)
    answers = SQ_ANSWER_RANGES.get(rule_key, {}).get(sq_id)
    if answers is None:
        raise ValueError(f"No answer range is defined for {rule_key} {sq_id}")
    return answers
