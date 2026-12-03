"""Run auditable reviewer cases for AI-generated cold-atom research claims."""
from __future__ import annotations
import json
from pathlib import Path
from physics_reviewer import audit_cases


def main() -> None:
    root = Path(__file__).resolve().parent
    cases = json.loads((root / "physics_review_benchmark" / "cases.json").read_text(encoding="utf-8"))
    verdicts = audit_cases(cases)
    report = {"benchmark": "Physics-aware AI research review for cold-atom Hall studies", "case_count": len(verdicts),
              "passed_cases": sum(item["passed"] for item in verdicts), "all_cases_passed": all(item["passed"] for item in verdicts),
              "warning": "Rule-based benchmark assists scientific review; expert review remains required.", "verdicts": verdicts}
    results = root / "results"; results.mkdir(exist_ok=True)
    (results / "physics_research_audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = ["# Physics Research Audit Report", "", f"Cases: {report['passed_cases']}/{report['case_count']} passed", ""]
    for item in verdicts:
        lines.append(f"## {item['case_id']} — {item['title']}")
        lines.append(item["claim"])
        for finding in item["findings"]:
            lines.append(f"- [{finding['severity']}] `{finding['rule_id']}`: {finding['problem']}  ")
            lines.append(f"  修复：{finding['required_fix']}  ")
            lines.append(f"  验收：{finding['acceptance_test']}")
        lines.append("")
    (results / "physics_research_audit.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key != "verdicts"}, ensure_ascii=False, indent=2))
    if not report["all_cases_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
