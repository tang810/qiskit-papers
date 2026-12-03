"""Rule-based physics reviewer for AI-generated Hall-research claims.

This is deliberately an auditable baseline: each verdict names the violated
physics/statistics rule, evidence, severity and a concrete acceptance test.
It is designed to be exercised by a coding agent, not to replace expert
scientific judgment.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class ReviewFinding:
    rule_id: str
    severity: str
    problem: str
    evidence: str
    required_fix: str
    acceptance_test: str


def review_research_case(case: dict[str, Any]) -> list[ReviewFinding]:
    """Evaluate declared metadata for known Hall-research failure modes."""
    meta = case["metadata"]
    findings: list[ReviewFinding] = []
    if meta.get("claims_flux_oddness") and not meta.get("flux_symmetry_checked"):
        findings.append(ReviewFinding("PHYS-001", "high", "磁通反转奇对称未被验证。", "主张 D_H(phi)=-D_H(-phi)，但没有正负磁通对照或硬约束。", "加入 flux-reflected 数据增广或独立 ±phi 测试。", "负磁通预测与正磁通预测之和在容差内为零。"))
    if meta.get("minimum_abs_current", float("inf")) < meta.get("current_stability_threshold", 1e-3):
        findings.append(ReviewFinding("NUM-002", "critical", "Hall 比值在近零纵向电流处病态。", f"min |J_x|={meta['minimum_abs_current']} 小于稳定阈值。", "剔除/重测低电流点并记录剔除规则；不得直接报告 P_y/J_x。", "所有纳入拟合的点满足 |J_x| >= 预注册阈值。"))
    if meta.get("observable_transform") and meta.get("claims_raw_hall_universality"):
        findings.append(ReviewFinding("DATA-003", "critical", "处理后 observable 被当作裸 Hall imbalance 使用。", f"observable_transform={meta['observable_transform']!r}。", "保留处理因子；改用匹配该 observable 的参考，或仅做探索性拟合。", "图表、JSON 与结论均标注 transform，且不与裸 D_H 阈值混用。"))
    if meta.get("system_rungs", 10**9) <= 3 and meta.get("claims_thermodynamic_universality"):
        findings.append(ReviewFinding("PHYS-004", "critical", "有限小体系被外推为热力学普适结论。", f"系统只有 {meta['system_rungs']} rungs。", "改为有限尺寸压力测试，或加入尺寸收敛/DMRG/TDVP 对照。", "结论明确限制于有限体系，或提供多尺寸收敛证据。"))
    if meta.get("seeds_reported", 0) < meta.get("seeds_evaluated", 0):
        findings.append(ReviewFinding("STAT-005", "high", "报告的随机种子少于已评估种子，存在 cherry-picking 风险。", f"evaluated={meta['seeds_evaluated']}，reported={meta['seeds_reported']}。", "报告所有 seed、均值、样本标准差和失败率。", "结果文件含完整 seed 级 CSV，汇总与原始行数一致。"))
    if meta.get("holdout_hash_matches") is False or meta.get("holdout_frozen_before_model_selection") is False:
        findings.append(ReviewFinding("STAT-006", "critical", "盲测完整性无法成立。", "输入哈希变化，或 holdout 在模型选择之后才冻结。", "在调参前冻结测试窗口与文件 SHA-256；内容变化后重新冻结。", "评估脚本验证 manifest SHA-256 与不重叠 train/test 分区。"))
    if meta.get("drift_amplitude", 0.) >= .06 and meta.get("policy") == "active" and meta.get("claims_policy_dominates"):
        findings.append(ReviewFinding("ROB-007", "high", "高漂移条件下将单一平台策略表述为无条件最优。", f"drift_amplitude={meta['drift_amplitude']}，但未比较 variance/hybrid。", "并列运行主动、最大方差、hybrid 和随机策略。", "报告所有策略的达标率、时间到精度与置信区间。"))
    if not meta.get("units_declared", True):
        findings.append(ReviewFinding("NUM-008", "medium", "控制量或观测量的单位/无量纲化未声明。", "无法判断 U、t、tau 和 observable 是否处于相同约定。", "声明 t_x=1 的无量纲化、tau 单位和所有缩放因子。", "输入 schema 与图轴明确写出单位或无量纲约定。"))
    return findings


def audit_cases(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return serializable verdicts and verify each case's expected rules."""
    results = []
    for case in cases:
        findings = review_research_case(case)
        actual = [finding.rule_id for finding in findings]
        expected = case["expected_rule_ids"]
        results.append({"case_id": case["case_id"], "title": case["title"], "claim": case["claim"],
                        "expected_rule_ids": expected, "actual_rule_ids": actual,
                        "passed": actual == expected, "findings": [asdict(finding) for finding in findings]})
    return results
