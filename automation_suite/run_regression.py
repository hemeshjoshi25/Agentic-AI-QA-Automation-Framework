"""pytest-bdd regression runner with suite filtering (--suite smoke|regression|all), Markdown report, and @heal_context trigger."""

import argparse
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

SUITE_DIR = Path(__file__).resolve().parent
REPORTS_DIR = SUITE_DIR / "reports"
ARTIFACTS_DIR = REPORTS_DIR / "artifacts"


def _safe_name(nodeid: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_.-]+", "_", nodeid).strip("_")


def _load_failure_artifact(classname: str, testcase_name: str) -> dict:
    """Match JUnit testcase to *_context.json saved by conftest.py on failure."""
    if not ARTIFACTS_DIR.exists():
        return {}
    # classname looks like 'step_defs.test_auth_steps'; test file is 'step_defs/test_auth_steps.py'
    rel_file = classname.replace(".", "/") + ".py"
    candidate_stem = _safe_name(f"{rel_file}::{testcase_name}")
    meta_file = ARTIFACTS_DIR / f"{candidate_stem}_context.json"
    if meta_file.exists():
        return json.loads(meta_file.read_text(encoding="utf-8"))
    for path in ARTIFACTS_DIR.glob("*_context.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        if testcase_name in data.get("nodeid", ""):
            return data
    return {}


def parse_junit_xml(xml_path: Path) -> list[dict]:
    records: list[dict] = []
    if not xml_path.exists():
        return records
    tree = ET.parse(xml_path)
    for case in tree.findall(".//testcase"):
        classname = case.attrib.get("classname", "")
        tc_name = case.attrib.get("name", "")
        name = f"{classname}::{tc_name}".strip(":")
        duration = round(float(case.attrib.get("time", "0")), 2)
        failure = case.find("failure")
        error = case.find("error")
        skipped = case.find("skipped")
        if failure is not None:
            status = "FAILED"
            msg = (failure.attrib.get("message", "") + "\n" + (failure.text or "")).strip()
        elif error is not None:
            status = "ERROR"
            msg = (error.attrib.get("message", "") + "\n" + (error.text or "")).strip()
        elif skipped is not None:
            status = "SKIPPED"
            msg = skipped.attrib.get("message", "")
        else:
            status = "PASSED"
            msg = ""

        artifact = _load_failure_artifact(classname, tc_name) if status in ("FAILED", "ERROR") else {}
        records.append(
            {
                "test": name,
                "status": status,
                "duration_s": duration,
                "error": msg,
                "heal_context": artifact.get("heal_context"),
                "screenshot": artifact.get("screenshot", ""),
                "trace": artifact.get("trace", ""),
                "browser_log": artifact.get("browser_log", ""),
            }
        )
    return records


def main() -> int:
    parser = argparse.ArgumentParser(description="Run pytest-bdd smoke or regression suite.")
    parser.add_argument(
        "--suite",
        choices=["smoke", "regression", "positive", "negative", "ui", "api", "all"],
        default="all",
        help="Select which marker suite to run: smoke, regression, positive, negative, ui, api, or all.",
    )
    args = parser.parse_args()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    junit_xml = REPORTS_DIR / "junit.xml"
    run_log = REPORTS_DIR / "latest_run.log"
    report_md = REPORTS_DIR / "latest_regression_report.md"
    trigger_file = REPORTS_DIR / "heal_trigger.json"

    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-c",
        str(SUITE_DIR / "pytest.ini"),
        f"--junitxml={junit_xml}",
    ]
    if args.suite != "all":
        cmd.extend(["-m", args.suite])
    proc = subprocess.run(cmd, cwd=str(SUITE_DIR), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(proc.stdout, end="")
    run_log.write_text(proc.stdout, encoding="utf-8")

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    records = parse_junit_xml(junit_xml)
    total = len(records)
    failures = [r for r in records if r["status"] in ("FAILED", "ERROR")]
    passed = sum(1 for r in records if r["status"] == "PASSED")

    lines = [
        f"# pytest-bdd Run Report ({args.suite.upper()})",
        "",
        f"- **Suite Mode**: `{args.suite}`",
        f"- **Run Timestamp (UTC)**: `{timestamp}`",
        f"- **Execution Log**: `{run_log}`",
        f"- **Total Scenarios**: `{total}` | **Passed**: `{passed}` | **Failed/Error**: `{len(failures)}`",
        f"- **Heal Triggered**: `{'YES — see heal_trigger.json' if failures else 'NO'}`",
        "",
        "| Scenario | Status | Duration (s) |",
        "| :--- | :--- | ---: |",
    ]
    for rec in records:
        lines.append(f"| `{rec['test']}` | **{rec['status']}** | {rec['duration_s']} |")

    if failures:
        lines.extend(["", "## Failure Details & Heal Trigger", ""])
        for fail in failures:
            lines.append(f"### `{fail['test']}` ({fail['status']})")
            if fail.get("heal_context"):
                lines.append(f"- **Heal Context**: `{json.dumps(fail['heal_context'])}`")
            if fail.get("screenshot"):
                lines.append(f"- **Screenshot**: `{fail['screenshot']}`")
            if fail.get("trace"):
                lines.append(f"- **Playwright Trace**: `{fail['trace']}`")
            if fail.get("browser_log"):
                lines.append(f"- **Browser Console/HTTP Log**: `{fail['browser_log']}`")
            lines.append(f"```text\n{fail['error']}\n```")

    report_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if proc.returncode != 0 or failures:
        trigger_payload = {
            "triggered": True,
            "timestamp_utc": timestamp,
            "next_agent": "qa-triager -> qa-healer",
            "report_path": str(report_md),
            "failures": failures,
        }
        trigger_file.write_text(json.dumps(trigger_payload, indent=2), encoding="utf-8")
        print(f"\n[HEAL TRIGGER] Failures detected. Written {trigger_file}")
        return proc.returncode or 1

    if trigger_file.exists():
        trigger_file.unlink()
    print(f"\n[REPORT] All {total} BDD scenarios passed. Report: {report_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
