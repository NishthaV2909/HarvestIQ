"""Single-register accounting for HarvestIQ. No client fields are exported."""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

REASONS = {
    "unchanged": {"as_received"},
    "corrected": {"unit_converted", "variety_mapped", "rate_normalised",
                  "date_normalised", "rejection_unit_inferred", "identity_coded"},
    "quarantined": {"duplicate", "test_row", "missing_required", "invalid_value",
                    "ambiguous_unit", "unresolved", "wrong_field_count", "blank_row"},
}
FIELDS = ["record_no", "outcome", "reasons"]


class CheckError(ValueError):
    """Fixed messages only. Never log raw records."""


def account(source_ids, decisions):
    """Each decision is (logical CSV record number, outcome, list of reason codes)."""
    source = list(source_ids)
    if not source or any(type(x) is not int or x < 1 for x in source):
        raise CheckError("Empty or invalid source inventory")
    expected = set(source)
    if len(expected) != len(source):
        raise CheckError("Duplicate source identifier")
    final = {}
    for number, state, reasons in decisions:
        if type(number) is not int or number not in expected or number in final:
            raise CheckError("Unexpected or repeated outcome identifier")
        if state not in REASONS or not reasons or not set(reasons) <= REASONS[state]:
            raise CheckError("Missing or incompatible reason code")
        final[number] = (state, "|".join(sorted(set(reasons))))
    if expected != set(final):
        raise CheckError("Some source records have no final outcome")
    counts = Counter(state for state, _ in final.values())
    loaded = counts["unchanged"] + counts["corrected"]
    diff = len(source) - loaded - counts["quarantined"]
    if diff:
        raise CheckError("Reconciliation failed")
    return [(n, *final[n]) for n in source], {
        "source": len(source), **{k: counts[k] for k in REASONS},
        "loaded": loaded, "difference": diff
    }


def inventory(path):
    """Comma-separated UTF-8 CSV. Header excluded. Count logical records, not lines."""
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f, strict=True)
        header = next(rows, [])
        if not header or any(not col.strip() for col in header) or len(set(header)) != len(header):
            raise CheckError("Invalid source header")
        result = {}
        for i, row in enumerate(rows, 1):
            result[i] = ("blank_row" if not any(x.strip() for x in row) else
                         "wrong_field_count" if len(row) != len(header) else None)
        return result


def reconcile(source, outcomes, register):
    if not re.fullmatch(r"R(0[1-9]|1[0-2])", register):
        raise CheckError("Use a register code R01 through R12")
    ids = inventory(source)
    decisions = []
    with Path(outcomes).open(encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f, strict=True)
        if next(rows, []) != FIELDS:
            raise CheckError("Invalid outcome header")
        for row in rows:
            if len(row) != 3 or not re.fullmatch(r"[1-9][0-9]{0,8}", row[0]):
                raise CheckError("Invalid outcome record")
            n, state, reasons = int(row[0]), row[1], row[2].split("|")
            if ids.get(n) and (state != "quarantined" or ids[n] not in reasons):
                raise CheckError("Structural error requires matching quarantine reason")
            decisions.append((n, state, reasons))
    ledger, summary = account(ids, decisions)
    return {"register": register, "counts": summary, "ledger": [
        dict(zip(FIELDS, record)) for record in ledger]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("outcomes")
    parser.add_argument("register")
    parser.add_argument("output")
    args = parser.parse_args()
    try:
        report = reconcile(args.source, args.outcomes, args.register)
        with Path(args.output).open("x", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(json.dumps(report["counts"]))
    except CheckError as error:
        parser.exit(1, str(error) + "\n")
    except (OSError, csv.Error, UnicodeError):
        parser.exit(1, "Check input format, access and that output does not already exist.\n")


if __name__ == "__main__":
    main()
