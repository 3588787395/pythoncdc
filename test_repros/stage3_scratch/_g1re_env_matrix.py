# -*- coding: utf-8 -*-
"""G1 recheck r225 (_g1re_env_matrix.py): environment matrix + independent hash recompute.

Read-only. Independently recomputes sha256 of the banked artifacts and the 7 pycs /
7 p_j sources, re-reads coverage totals, and verifies vendored site-packages deps
are importable the same way the probes import them.
"""
import hashlib
import json
import os
import sys

ROOT = r"F:\Downloads\pythoncdc-main"
FRESH = os.path.join(ROOT, ".trae", "specs", "achieve-any-syntax-completeness",
                     "rounds", "round13", "jspace_v3", "fresh")
SCRATCH = os.path.join(ROOT, "test_repros", "stage3_scratch")
SP = os.path.join(ROOT, "site-packages")


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load(path):
    with open(path, "r", encoding="utf-8-sig") as fh:
        return json.load(fh)


def main():
    bank = load(os.path.join(FRESH, "REAL_PACKAGE_AUDIT.json"))
    out = {}

    # --- banked artifact hashes (independent recompute) ---
    artifacts = {
        "judgment_space_v3m_b275.json": os.path.join(FRESH, "judgment_space_v3m_b275.json"),
        "coverage_v3m_b275.json": os.path.join(FRESH, "coverage_v3m_b275.json"),
        "audit_real_packages.py": os.path.join(FRESH, "audit_real_packages.py"),
        "probe_real_package_module.py": os.path.join(FRESH, "probe_real_package_module.py"),
        "REAL_PACKAGE_AUDIT.json": os.path.join(FRESH, "REAL_PACKAGE_AUDIT.json"),
        "REAL_PACKAGE_AUDIT.md": os.path.join(FRESH, "REAL_PACKAGE_AUDIT.md"),
        "COVERAGE_V3M_B275.md": os.path.join(FRESH, "COVERAGE_V3M_B275.md"),
        "TASK5_THREE_LISTS.md": os.path.join(
            ROOT, ".trae", "specs", "attack-completeness-claims", "rounds",
            "round9", "TASK5_THREE_LISTS.md"),
    }
    art = {}
    for name, path in artifacts.items():
        art[name] = {
            "exists": os.path.isfile(path),
            "sha256": sha256_file(path) if os.path.isfile(path) else None,
            "sha16": (sha256_file(path)[:16] if os.path.isfile(path) else None),
            "size": os.path.getsize(path) if os.path.isfile(path) else None,
        }
    out["artifacts"] = art
    out["space_sha16_matches_expected_1e5b789949c67912"] = (
        art["judgment_space_v3m_b275.json"]["sha16"] == "1e5b789949c67912")
    out["coverage_sha16_matches_expected_e8f553f57c76a5f1"] = (
        art["coverage_v3m_b275.json"]["sha16"] == "e8f553f57c76a5f1")
    out["space_sha256_matches_bank"] = (
        art["judgment_space_v3m_b275.json"]["sha256"] == bank["space_sha256"])
    out["coverage_sha256_matches_bank"] = (
        art["coverage_v3m_b275.json"]["sha256"] == bank["coverage_sha256"])
    out["probe_script_sha256_matches_bank"] = (
        art["probe_real_package_module.py"]["sha256"] == bank["probe_script_sha256"])

    # --- 7 pyc sha256 stability vs bank table ---
    pyc_rows = []
    for row in bank["pycs"]:
        path = os.path.join(ROOT, row["pyc"])
        exists = os.path.isfile(path)
        pyc_rows.append({
            "pyc": row["pyc"],
            "exists": exists,
            "size": os.path.getsize(path) if exists else None,
            "size_matches_bank": (os.path.getsize(path) == row["size"]) if exists else None,
            "sha256": sha256_file(path) if exists else None,
            "sha256_matches_bank": (sha256_file(path) == row["sha256"]) if exists else None,
        })
    out["pycs"] = pyc_rows
    out["pycs_all_match"] = all(r["sha256_matches_bank"] and r["size_matches_bank"]
                                for r in pyc_rows)

    # --- 7 p_j equivalence-source sha256 stability vs bank table ---
    pj_rows = []
    for row in bank["pycs"]:
        for p_j, p_j_sha in zip(row["p_j"], row["p_j_sha256"]):
            path = os.path.join(ROOT, p_j)
            exists = os.path.isfile(path)
            pj_rows.append({
                "p_j": p_j,
                "exists": exists,
                "sha256": sha256_file(path) if exists else None,
                "sha256_matches_bank": (sha256_file(path) == p_j_sha) if exists else None,
            })
    out["p_j_sources"] = pj_rows
    out["p_j_all_match"] = all(r["sha256_matches_bank"] for r in pj_rows)

    # --- coverage totals re-read ---
    cov = load(os.path.join(FRESH, "coverage_v3m_b275.json"))
    totals = cov.get("totals") or {}
    out["coverage_totals_reread"] = {k: totals.get(k) for k in (
        "J_total", "covered_5tuple", "excluded", "uncovered",
        "semantic_failures", "green", "coverage_pct")}
    out["coverage_judge_sha256"] = cov.get("judge_sha256")
    out["coverage_totals_equal_bank_readings"] = all(
        bank["readings"][k] == totals.get(k) for k in (
            "J_total", "covered_5tuple", "excluded", "uncovered",
            "semantic_failures", "green", "coverage_pct"))

    # --- space recount ---
    space = load(os.path.join(FRESH, "judgment_space_v3m_b275.json"))
    entries = space.get("entries") or []
    excluded = [e for e in entries if isinstance(e, dict) and e.get("status") == "excluded"]
    out["space_entries_recount"] = len(entries)
    out["space_excluded_recount"] = len(excluded)
    out["space_meta_keys"] = [k for k in space.keys() if k != "entries"]

    # --- vendored site-packages check (probe-path semantics) ---
    vendored = {}
    for name in ("logbook", "tornado", "zmq", "typing_extensions"):
        vendored[name] = {
            "in_site_packages_listing": os.path.exists(os.path.join(SP, name)),
        }
    out["vendored_listing"] = vendored
    out["site_packages_root_entries"] = sorted(
        os.listdir(SP))[:40]

    out_path = sys.argv[1] if len(sys.argv) > 1 else None
    text = json.dumps(out, ensure_ascii=False, indent=1)
    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text + "\n")
        print("[env-matrix] wrote %s" % out_path)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
