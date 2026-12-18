"""Rule-based RoB 2 domain judgement utilities.

The NC-to-Non-classifiable rule is a study-specific extension.
"""

NON_CLASSIFIABLE_LABEL = "Non-classifiable"


def should_force_non_classifiable(sq_answers: list[dict]) -> bool:
    """Force domain judgment to Non-classifiable if any SQ answer is NC.
    NC means that the available DLRUs do not address the signalling question.
    """
    for sq in sq_answers or []:
        answer = str(sq.get("answer", "")).strip().upper()
        if answer == "NC":
            return True
    return False


def rob2_domain_judgment(
    domain: str,
    answers: dict[str, str],
    effect_type: str = "assignment",
) -> str:
    """Calculate a domain judgement from signalling-question answers."""
    A = {k: v.strip().upper() for k, v in answers.items() if v}

    def in_set(q, s):
        return A.get(q, "NI") in s

    # --- DOMAIN 1 ---
    if domain == "Domain 1":
        # Low risk
        if (
            in_set("1.2", {"Y", "PY"})
            and in_set("1.1", {"Y", "NI", "PY"})
            and in_set("1.3", {"N", "PN", "NI"})
        ):
            return "Low risk"
        # High risk
        elif (A.get("1.2") == "NI" and in_set("1.3", {"Y", "PY"})) or in_set(
            "1.2", {"N", "PN"}
        ):
            return "High risk"
        # Some concerns
        elif (
            in_set("1.2", {"Y", "PY"})
            and (
                (in_set("1.1", {"Y", "NI", "PY"}) and in_set("1.3", {"Y", "PY"}))
                or in_set("1.1", {"N", "PN"})
            )
        ) or (A.get("1.2") == "NI" and in_set("1.3", {"N", "NI", "PN"})):
            return "Some concerns"
        else:
            return "Some concerns"

    # --- DOMAIN 2 ---
    elif domain == "Domain 2":
        # === Effect of assignment to intervention ===
        if effect_type == "assignment":
            # --- Part 1 ---
            if (in_set("2.1", {"N", "PN"}) and in_set("2.2", {"N", "PN"})) or (
                (in_set("2.1", {"Y", "PY", "NI"}) or in_set("2.2", {"Y", "PY", "NI"}))
                and in_set("2.3", {"N", "PN"})
            ):
                part1 = "Low risk"
            elif (
                (
                    (
                        in_set("2.1", {"Y", "PY", "NI"})
                        or in_set("2.2", {"Y", "PY", "NI"})
                    )
                    and A.get("2.3") == "NI"
                )
                or (
                    (
                        in_set("2.1", {"Y", "PY", "NI"})
                        or in_set("2.2", {"Y", "PY", "NI"})
                    )
                    and in_set("2.3", {"Y", "PY"})
                    and in_set("2.4", {"N", "PN"})
                )
                or (
                    (
                        in_set("2.1", {"Y", "PY", "NI"})
                        or in_set("2.2", {"Y", "PY", "NI"})
                    )
                    and in_set("2.3", {"Y", "PY"})
                    and in_set("2.4", {"Y", "PY", "NI"})
                    and in_set("2.5", {"Y", "PY"})
                )
            ):
                part1 = "Some concerns"
            elif (
                (in_set("2.1", {"Y", "PY", "NI"}) or in_set("2.2", {"Y", "PY", "NI"}))
                and in_set("2.3", {"Y", "PY"})
                and in_set("2.4", {"Y", "PY", "NI"})
                and in_set("2.5", {"N", "PN", "NI"})
            ):
                part1 = "High risk"
            else:
                part1 = "Some concerns"

            # --- Part 2 ---
            if in_set("2.6", {"Y", "PY"}):
                part2 = "Low risk"
            elif in_set("2.6", {"N", "PN", "NI"}) and in_set("2.7", {"N", "PN"}):
                part2 = "Some concerns"
            elif in_set("2.6", {"N", "PN", "NI"}) and in_set("2.7", {"Y", "PY", "NI"}):
                part2 = "High risk"
            else:
                part2 = "Some concerns"

            # --- Overall Domain 2 Judgment ---
            if part1 == "Low risk" and part2 == "Low risk":
                return "Low risk"
            elif (
                part1 in {"Low risk", "Some concerns"} and part2 == "Some concerns"
            ) or (part2 in {"Low risk", "Some concerns"} and part1 == "Some concerns"):
                return "Some concerns"
            else:
                return "High risk"

        # === Effect of adherence to intervention ===
        elif effect_type == "adherence":
            if (
                in_set("2.1", {"N", "PN"})
                and in_set("2.2", {"N", "PN"})
                and in_set("2.4", {"NA", "N", "PN"})
                and in_set("2.5", {"NA", "N", "PN"})
            ) or (
                (in_set("2.1", {"Y", "PY", "NI"}) or in_set("2.2", {"Y", "PY", "NI"}))
                and in_set("2.3", {"NA", "Y", "PY"})
                and in_set("2.4", {"NA", "N", "PN"})
                and in_set("2.5", {"NA", "N", "PN"})
            ):
                return "Low risk"
            elif (
                (in_set("2.1", {"Y", "PY", "NI"}) or in_set("2.2", {"Y", "PY", "NI"}))
                and in_set("2.3", {"NA", "Y", "PY"})
                and (
                    in_set("2.4", {"Y", "PY", "NI"}) or in_set("2.5", {"Y", "PY", "NI"})
                )
                and in_set("2.6", {"Y", "PY"})
            ) or (
                (in_set("2.1", {"Y", "PY", "NI"}) or in_set("2.2", {"Y", "PY", "NI"}))
                and in_set("2.3", {"NI", "N", "PN"})
                and in_set("2.6", {"Y", "PY"})
            ):
                return "Some concerns"
            elif (
                (in_set("2.1", {"Y", "PY", "NI"}) or in_set("2.2", {"Y", "PY", "NI"}))
                and in_set("2.3", {"NA", "Y", "PY"})
                and (
                    in_set("2.4", {"Y", "PY", "NI"}) or in_set("2.5", {"Y", "PY", "NI"})
                )
                and in_set("2.6", {"NI", "N", "PN"})
            ) or (
                (in_set("2.1", {"Y", "PY", "NI"}) or in_set("2.2", {"Y", "PY", "NI"}))
                and in_set("2.3", {"NI", "N", "PN"})
                and in_set("2.6", {"NI", "N", "PN"})
            ):
                return "High risk"
            else:
                return "Some concerns"
        raise ValueError(f"Unsupported Domain 2 effect type: {effect_type}")

    # --- DOMAIN 3 ---
    elif domain == "Domain 3":
        if in_set("3.1", {"Y", "PY"}):
            return "Low risk"
        elif (in_set("3.1", {"N", "PN", "NI"}) and in_set("3.2", {"Y", "PY"})) or (
            in_set("3.1", {"N", "PN", "NI"})
            and in_set("3.2", {"N", "PN"})
            and in_set("3.3", {"N", "PN"})
        ):
            return "Low risk"
        elif (
            in_set("3.1", {"N", "PN", "NI"})
            and in_set("3.2", {"N", "PN"})
            and in_set("3.3", {"Y", "PY", "NI"})
            and in_set("3.4", {"Y", "PY", "NI"})
        ):
            return "High risk"
        elif (
            in_set("3.1", {"N", "PN", "NI"})
            and in_set("3.2", {"N", "PN"})
            and in_set("3.3", {"Y", "PY", "NI"})
            and in_set("3.4", {"N", "PN"})
        ):
            return "Some concerns"
        else:
            return "Some concerns"

    # --- DOMAIN 4 ---
    elif domain == "Domain 4":
        # HIGH RISK first
        if (
            in_set("4.1", {"Y", "PY"})
            or (in_set("4.1", {"N", "PN", "NI"}) and in_set("4.2", {"Y", "PY"}))
            or (
                in_set("4.1", {"N", "PN", "NI"})
                and in_set("4.2", {"N", "PN", "NI"})
                and in_set("4.3", {"Y", "PY", "NI"})
                and in_set("4.4", {"Y", "PY", "NI"})
                and in_set("4.5", {"Y", "PY", "NI"})
            )
        ):
            return "High risk"
        # THEN Some concerns
        elif (
            (
                in_set("4.1", {"N", "PN", "NI"})
                and A.get("4.2") == "NI"
                and in_set("4.3", {"N", "PN"})
            )
            or (
                in_set("4.1", {"N", "PN", "NI"})
                and A.get("4.2") == "NI"
                and in_set("4.3", {"Y", "PY", "NI"})
                and in_set("4.4", {"N", "PN"})
            )
            or (
                in_set("4.1", {"N", "PN", "NI"})
                and in_set("4.2", {"N", "PN", "NI"})
                and in_set("4.3", {"Y", "PY", "NI"})
                and in_set("4.4", {"Y", "PY", "NI"})
                and in_set("4.5", {"N", "PN"})
            )
        ):
            return "Some concerns"
        # THEN Low risk
        elif (
            in_set("4.1", {"N", "PN", "NI"})
            and in_set("4.2", {"N", "PN"})
            and in_set("4.3", {"N", "PN"})
        ) or (
            in_set("4.1", {"N", "PN", "NI"})
            and in_set("4.2", {"N", "PN"})
            and in_set("4.3", {"Y", "PY", "NI"})
            and in_set("4.4", {"N", "PN"})
        ):
            return "Low risk"
        else:
            return "Some concerns"

    # --- DOMAIN 5 ---
    elif domain == "Domain 5":
        if in_set("5.2", {"Y", "PY"}) or in_set("5.3", {"Y", "PY"}):
            return "High risk"
        elif (
            in_set("5.2", {"N", "PN"})
            and in_set("5.3", {"N", "PN"})
            and in_set("5.1", {"Y", "PY"})
        ):
            return "Low risk"
        elif (
            (
                in_set("5.2", {"N", "PN"})
                and in_set("5.3", {"N", "PN"})
                and in_set("5.1", {"N", "PN", "NI"})
            )
            or (in_set("5.2", {"N", "PN", "NI"}) and A.get("5.3") == "NI")
            or (A.get("5.2") == "NI" and in_set("5.3", {"N", "PN", "NI"}))
        ):
            return "Some concerns"
        return "Some concerns"

    raise ValueError(f"Unsupported domain: {domain}")
