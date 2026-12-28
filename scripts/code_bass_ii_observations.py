"""Create a conservative, rule-based draft coding sidecar for BASS-II notes.

This is an annotation aid, not an outcome model. It never edits the harmonised
dataset and marks every coded row as provisional pending source review.
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

if __package__:
    from .reconcile_bass_ii import ROOT
else:  # Support direct `python scripts/code_bass_ii_observations.py` execution.
    from reconcile_bass_ii import ROOT


SOURCE = ROOT / "data/processed/audit/bass_ii_gas_observations_extraction.csv"
PILOT = ROOT / "data/processed/audit/bass_ii_outcome_coding_pilot.csv"
DEFAULT_OUTPUT = ROOT / "data/processed/audit/bass_ii_outcome_coding_draft.csv"

_NO_IGNITION = re.compile(
    r"\b(?:did not ignite|didn't ignite|would not ignite|failed to ignite|no ignition|ignition failed)\b", re.I
)
_ATTEMPT = re.compile(r"\b(?:tried|attempt(?:ed|ing)?) to ignite\b|\bignition attempts?\b", re.I)
_BRIEF_IGNITION = re.compile(
    r"\b(?:brief(?:ly)? ignition|ignited briefly|brief ignition flash|brief flash|flame would not sustain|"
    r"brief flames? go out|flame only briefly flashed)\b", re.I
)
_EXPLICIT_BRIEF_IGNITION = re.compile(
    r"\b(?:brief(?:ly)? ignition|ignited briefly|brief ignition flash|brief flash|"
    r"brief flames? go out|flame only briefly flashed)\b", re.I
)
_HARD_TO_IGNITE = re.compile(r"\b(?:hard|difficult) to ignite\b", re.I)
_IGNITION = re.compile(r"\b(?:ignited|ignition|ignites|ignite)\b", re.I)
_BURN_ACTIVITY = re.compile(
    r"\b(?:burned|burning|burnt|burns)\b|"
    r"\b(?:stable|steady|long|prolonged|\d+\s*[- ]?\s*min(?:ute)?s?)\s+burn\b",
    re.I,
)
_OBSERVED_FLAME = re.compile(
    r"\b(?:blue|steady|stable|small|dim|sooty|bright|long)\s+flame\b|"
    r"\bflame\s+(?:was|is|remained|got|went|extinguished|died|persisted|spread|burned|burning)\b",
    re.I,
)
_NO_SPREAD = re.compile(
    r"\b(?:did not spread|didn't spread|would not spread|no spread|never spread|not spread at all)\b", re.I
)
_LIMITED_TO_IGNITER = re.compile(
    r"\b(?:before|without) spreading beyond (?:the )?igniter\b|"
    r"\b(?:did not|didn't|would not) spread beyond (?:the )?igniter\b", re.I
)
_SPREAD = re.compile(r"\b(?:spread(?:s|ing)?|propagated|propagation)\b", re.I)
_SPREAD_TARGET = re.compile(r"\b(?:(?:limiting|critical|target(?:ed)?)\s+)?spread\s+rate\b", re.I)
_PARTIAL = re.compile(
    r"\bspread(?:s|ing)?\b.{0,65}\b(?:halfway|half the sample|\d+(?:\.\d+)?\s*(?:/\s*\d+|%|percent)\s+of (?:the )?sample|\d+(?:\.\d+)?\s*(?:cm|mm)\s+of (?:the )?sample)\b",
    re.I,
)
_FULL = re.compile(
    r"\bspread(?:s|ing)?\b.{0,65}\b(?:the full length|full sample|whole sample|entire sample|end[- ]to[- ]end|to the end of the sample)\b",
    re.I,
)
_NO_BLOWOFF = re.compile(
    r"\b(?:did not|didn't|no|without)\s+blow[- ]?off\b|"
    r"\btried\b.{0,50}\bblow[- ]?off\b.{0,25}\b(?:but )?did not\b", re.I
)
_BLOWOFF = re.compile(r"\b(?:blow[- ]?off|blew off)\b", re.I)
_SELF_EXTINCTION = re.compile(
    r"\b(?:self\s*[-–]\s*extinguish\w*|self extinguish\w*|went out on its own|"
    r"go(?:es)? out on its own|extinguished on its own)\b", re.I
)
_OPERATOR = re.compile(
    r"\b(?:turned|turning|turn|shut|stopped|stop(?:ped)?)\b.{0,35}\b(?:flow|fan|pot)\b|"
    r"\b(?:flow|fan|pot)\b.{0,25}\b(?:off|down|reduced|decreased)\b", re.I
)
_EXTINCTION = re.compile(
    r"\b(?:extinguish\w*|extinction|quenched|quench|went out|go(?:es)? out|blew out|flame died|flame out)\b", re.I
)
_STILL_BURNING = re.compile(r"\bstill (?:burning|flaming)\b|\bflame remained\b", re.I)


def code_observation(text: str) -> dict[str, str]:
    """Map only explicit phrases; uncertain and absent evidence stays visible."""
    cleaned = " ".join((text or "").split())
    if not cleaned or re.fullmatch(r"[-–—\s]+", cleaned):
        return {
            "ignition_result": "not_reported",
            "spread_evidence": "not_reported",
            "spread_extent": "not_reported",
            "blowoff_evidence": "not_reported",
            "termination_event": "not_reported",
            "evidence_cues": "observation cell blank or dash-only",
            "coding_rationale": "No observation wording is available to support an outcome code.",
        }

    limited_to_igniter = bool(_LIMITED_TO_IGNITER.search(cleaned))
    no_spread = bool(_NO_SPREAD.search(_LIMITED_TO_IGNITER.sub("", cleaned)))
    positive_spread_text = _LIMITED_TO_IGNITER.sub("", _NO_SPREAD.sub("", cleaned))
    observed_spread_text = _SPREAD_TARGET.sub("", positive_spread_text)
    spread_mentions = bool(_SPREAD.search(observed_spread_text))

    cues: list[str] = []
    no_ignite = bool(_NO_IGNITION.search(cleaned))
    attempted = bool(_ATTEMPT.search(cleaned))
    brief = bool(_BRIEF_IGNITION.search(cleaned))
    ignition_mentions = bool(_IGNITION.search(_ATTEMPT.sub("", cleaned)))
    if no_ignite:
        ignition = "explicit_no_ignition_reported"
        cues.append("explicit no-ignition wording")
    elif attempted and re.search(r"would not sustain", cleaned, re.I):
        ignition = "ambiguous"
        cues.append("attempted ignition; momentary ignition not established")
    elif _EXPLICIT_BRIEF_IGNITION.search(cleaned):
        ignition = "brief_or_unsustained_ignition_reported"
        cues.append("brief flame/ignition explicitly reported")
    elif (
        ignition_mentions
        or _BURN_ACTIVITY.search(cleaned)
        or _OBSERVED_FLAME.search(cleaned)
        or spread_mentions
        or _EXTINCTION.search(cleaned)
        or (_BLOWOFF.search(cleaned) and not _NO_BLOWOFF.search(cleaned))
    ):
        ignition = "ignition_established_reported"
        cues.append("successful ignition or observed flame/burn termination wording")
    elif attempted or _HARD_TO_IGNITE.search(cleaned):
        ignition = "ambiguous"
        cues.append("ignition attempt/difficulty stated without explicit successful ignition")
    elif brief:
        ignition = "brief_or_unsustained_ignition_reported"
        cues.append("brief or unsustained ignition wording")
    else:
        ignition = "not_reported"

    if limited_to_igniter:
        spread = "limited_to_igniter_region_reported"
        cues.append("spread beyond igniter explicitly not reported")
    elif no_spread and spread_mentions:
        spread = "ambiguous"
        cues.append("both positive and negative spread wording")
    elif no_spread:
        spread = "no_spread_reported"
        cues.append("explicit no-spread wording")
    elif spread_mentions:
        spread = "spread_reported"
        cues.append("spread wording")
    else:
        spread = "not_reported"

    if spread == "no_spread_reported" or ignition == "explicit_no_ignition_reported":
        extent = "not_applicable"
    elif spread == "limited_to_igniter_region_reported":
        extent = "not_beyond_igniter_reported"
    elif spread == "ambiguous":
        extent = "ambiguous"
    elif _FULL.search(cleaned):
        extent = "full_sample_reported"
        cues.append("explicit full extent wording")
    elif _PARTIAL.search(cleaned):
        extent = "partial_sample_reported"
        cues.append("explicit partial extent wording")
    elif spread == "spread_reported":
        extent = "extent_unspecified"
    else:
        extent = "not_reported"

    no_blowoff = bool(_NO_BLOWOFF.search(cleaned))
    blowoff_mentioned = bool(_BLOWOFF.search(cleaned))
    if no_blowoff and blowoff_mentioned:
        blowoff = "blowoff_explicitly_not_reported"
        cues.append("explicit no-blowoff wording")
    elif blowoff_mentioned:
        blowoff = "blowoff_reported"
        cues.append("blowoff wording")
    else:
        blowoff = "not_reported"

    termination: list[str] = []
    if _SELF_EXTINCTION.search(cleaned):
        termination.append("self_extinction_reported")
        cues.append("self-extinction wording")
    if blowoff == "blowoff_reported":
        termination.append("blowoff_reported")
    if _OPERATOR.search(cleaned):
        termination.append("operator_intervention_reported")
        cues.append("operator flow/fan/pot change wording")
    if _EXTINCTION.search(cleaned) and not _SELF_EXTINCTION.search(cleaned):
        termination.append("extinction_reported_unspecified")
        cues.append("extinction wording")
    if _STILL_BURNING.search(cleaned):
        termination.append("still_burning_at_end_reported")
        cues.append("still-burning wording")
    if not termination:
        termination = ["not_reported"]

    rationale = "Explicit phrase matching only; no physical outcome or mechanism is inferred."
    return {
        "ignition_result": ignition,
        "spread_evidence": spread,
        "spread_extent": extent,
        "blowoff_evidence": blowoff,
        "termination_event": "|".join(dict.fromkeys(termination)),
        "evidence_cues": "|".join(dict.fromkeys(cues)) or "no coded outcome cue found",
        "coding_rationale": rationale,
    }


def build_draft(source_rows: list[dict[str, str]]) -> list[dict[str, str]]:
    output: list[dict[str, str]] = []
    for row in source_rows:
        matched = row["appendix_row_status"] == "matched_text_layer"
        codes = code_observation(row["appendix_observation_raw"]) if matched else code_observation("")
        output.append({
            "pi": row["pi"],
            "test_id": row["test_id"],
            "psi_csv_line": row["psi_csv_line"],
            "report_printed_page": row["report_printed_page"],
            "source_text_status": row["text_extraction_review_status"],
            "appendix_observation_raw": row["appendix_observation_raw"],
            **codes,
            "coding_status": "provisional_ai_rule_based_unverified" if matched else "not_in_appendix_a_uncoded",
            "coding_method": "explicit_phrase_rules_v1",
        })
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    with SOURCE.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    coded = build_draft(rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(coded[0]))
        writer.writeheader()
        writer.writerows(coded)
    provisional = sum(row["coding_status"] == "provisional_ai_rule_based_unverified" for row in coded)
    print(f"output={args.output.relative_to(ROOT) if args.output.is_relative_to(ROOT) else args.output}")
    print(f"psi_rows={len(coded)} provisional_appendix_rows={provisional} uncoded_not_in_appendix={len(coded)-provisional}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
