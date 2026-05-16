"""
报告生成节点 - 生成合同审查报告PDF
"""
import os
import json
import datetime
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import DocumentGenerationClient
from graphs.state import ReportGenInput, ReportGenOutput


def _severity_emoji(severity: str) -> str:
    """根据严重等级返回对应emoji"""
    mapping = {"high": "🔴", "medium": "🟡", "low": "🟢"}
    return mapping.get(severity, "⚪")


def _build_report_markdown(state: ReportGenInput) -> str:
    """构建审查报告的Markdown内容"""
    today = datetime.date.today().strftime("%Y-%m-%d")

    # 风险等级emoji
    risk_level_emoji = {"低风险": "✅", "中风险": "⚠️", "高风险": "🔴"}
    level_emoji = risk_level_emoji.get(state.risk_level, "⚪")

    # 统计风险点
    high_risks = [r for r in state.risk_points if r.get("severity") == "high"]
    medium_risks = [r for r in state.risk_points if r.get("severity") == "medium"]
    low_risks = [r for r in state.risk_points if r.get("severity") == "low"]

    # 统计合规问题
    non_compliant = [c for c in state.compliance_issues if c.get("status") == "不合规"]
    pending = [c for c in state.compliance_issues if c.get("status") == "待确认"]

    # 条款分类统计
    clause_categories = state.clause_structure.get("分类", {})
    total_clauses = state.clause_structure.get("总条数", 0)

    lines = []
    lines.append("# 合同审查报告")
    lines.append("")
    lines.append(f"**审查日期**: {today}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 风险评分: {state.risk_score:.1f}  |  风险等级: {level_emoji} {state.risk_level}")
    lines.append("")
    lines.append(f"> {state.overall_assessment}")
    lines.append("")
    lines.append("---")
    lines.append("")

    # 一、合同概览
    lines.append("## 一、合同概览")
    lines.append("")
    lines.append(f"- **总条款数**: {total_clauses} 条")
    lines.append(f"- **审查日期**: {today}")
    lines.append("")

    # 二、条款分类
    lines.append("## 二、条款分类")
    lines.append("")
    lines.append("| 条款类型 | 数量 | 涉及条款 |")
    lines.append("|---------|------|---------|")
    for category, clauses in clause_categories.items():
        clause_nums = []
        for c in clauses:
            # 提取条款编号
            parts = c.split(" ")[0] if c else ""
            clause_nums.append(parts)
        nums_str = ", ".join(clause_nums) if clause_nums else "-"
        lines.append(f"| {category} | {len(clauses)} | {nums_str} |")
    lines.append("")

    # 三、风险点识别
    lines.append("## 三、风险点识别")
    lines.append("")
    lines.append(f"- 🔴 **高风险**: {len(high_risks)} 项")
    lines.append(f"- 🟡 **中风险**: {len(medium_risks)} 项")
    lines.append(f"- 🟢 **低风险**: {len(low_risks)} 项")
    lines.append("")

    if state.risk_points:
        lines.append("| 条款 | 风险类型 | 严重等级 | 描述 | 法律依据 |")
        lines.append("|------|---------|---------|------|---------|")
        for r in state.risk_points:
            emoji = _severity_emoji(r.get("severity", "low"))
            lines.append(
                f"| {r.get('clause', '-')} | {r.get('risk_type', '-')} | {emoji} {r.get('severity', '-')} "
                f"| {r.get('description', '-')} | {r.get('legal_basis', '-')} |"
            )
        lines.append("")

    # 四、合规性问题
    lines.append("## 四、合规性问题")
    lines.append("")
    lines.append(f"- ❌ **不合规**: {len(non_compliant)} 项")
    lines.append(f"- ⚠️ **待确认**: {len(pending)} 项")
    lines.append("")

    if state.compliance_issues:
        lines.append("| 条款 | 问题 | 法规 | 状态 | 修改建议 |")
        lines.append("|------|------|------|------|---------|")
        for c in state.compliance_issues:
            status_emoji = "❌" if c.get("status") == "不合规" else "⚠️"
            lines.append(
                f"| {c.get('clause', '-')} | {c.get('issue', '-')} | {c.get('regulation', '-')} "
                f"| {status_emoji} {c.get('status', '-')} | {c.get('suggest_fix', '-')} |"
            )
        lines.append("")

    # 五、修改建议
    lines.append("## 五、修改建议")
    lines.append("")
    lines.append(f"建议修改 **{len(state.suggestions)}** 处")
    lines.append("")

    for i, s in enumerate(state.suggestions, 1):
        lines.append(f"### 建议 {i}: {s.get('clause', '-')}")
        lines.append("")
        lines.append(f"- **原文**: {s.get('original', '-')}")
        lines.append(f"- **建议修改**: {s.get('suggested', '-')}")
        lines.append(f"- **理由**: {s.get('reason', '-')}")
        lines.append("")

    # 六、谈判优先级
    lines.append("## 六、谈判优先级建议")
    lines.append("")

    if state.negotiation_priority:
        for i, item in enumerate(state.negotiation_priority, 1):
            lines.append(f"{i}. {item}")
    lines.append("")

    # 七、各维度评分
    lines.append("## 七、各维度评分")
    lines.append("")
    lines.append("| 维度 | 评分 |")
    lines.append("|------|------|")
    for dim, score in state.dimension_scores.items():
        lines.append(f"| {dim} | {score} |")
    lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("*本报告由AI自动生成，仅供参考，不构成法律意见。*")

    return "\n".join(lines)


def report_gen_node(
    state: ReportGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context],
) -> ReportGenOutput:
    """
    title: 报告生成
    desc: 将所有分析结果整合为Markdown格式的审查报告，并生成PDF
    integrations: 文档生成
    """
    ctx = runtime.context

    # 构建Markdown报告
    markdown_content = _build_report_markdown(state)

    # 生成PDF
    client = DocumentGenerationClient()
    report_url = client.create_pdf_from_markdown(markdown_content, "contract_review_report")

    return ReportGenOutput(report_url=report_url)