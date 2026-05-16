"""
合同审查工作流 - 主图编排
4路并行分析 + 汇聚评分 + 报告生成
"""
from langgraph.graph import StateGraph, END
from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
)
from graphs.nodes.contract_parse_node import contract_parse_node
from graphs.nodes.clause_classify_node import clause_classify_node
from graphs.nodes.risk_identify_node import risk_identify_node
from graphs.nodes.compliance_check_node import compliance_check_node
from graphs.nodes.modify_suggest_node import modify_suggest_node
from graphs.nodes.risk_scoring_node import risk_scoring_node
from graphs.nodes.report_gen_node import report_gen_node

# 创建状态图
builder = StateGraph(
    GlobalState,
    input_schema=GraphInput,
    output_schema=GraphOutput,
)

# ============================================================
# 添加节点
# ============================================================

# ① 合同解析（Task节点）
builder.add_node("contract_parse", contract_parse_node)

# ② 条款分类（Agent节点 - lite模型）
builder.add_node(
    "clause_classify",
    clause_classify_node,
    metadata={"type": "agent", "llm_cfg": "config/clause_classify_llm_cfg.json"},
)

# ③ 风险识别（Agent节点 - lite模型）
builder.add_node(
    "risk_identify",
    risk_identify_node,
    metadata={"type": "agent", "llm_cfg": "config/risk_identify_llm_cfg.json"},
)

# ④ 合规检查（Agent节点 - lite模型）
builder.add_node(
    "compliance_check",
    compliance_check_node,
    metadata={"type": "agent", "llm_cfg": "config/compliance_check_llm_cfg.json"},
)

# ⑤ 修改建议（Agent节点 - lite模型）
builder.add_node(
    "modify_suggest",
    modify_suggest_node,
    metadata={"type": "agent", "llm_cfg": "config/modify_suggest_llm_cfg.json"},
)

# ⑥ 风险评分（Agent节点 - pro模型）
builder.add_node(
    "risk_scoring",
    risk_scoring_node,
    metadata={"type": "agent", "llm_cfg": "config/risk_scoring_llm_cfg.json"},
)

# ⑦ 报告生成（Task节点）
builder.add_node("report_gen", report_gen_node)

# ============================================================
# 添加边 - 构建DAG
# ============================================================

# 入口：合同解析
builder.set_entry_point("contract_parse")

# 合同解析 → 4路并行分析
builder.add_edge("contract_parse", "clause_classify")
builder.add_edge("contract_parse", "risk_identify")
builder.add_edge("contract_parse", "compliance_check")
builder.add_edge("contract_parse", "modify_suggest")

# 4路并行汇聚 → 风险评分（等待所有4路完成）
builder.add_edge(
    ["clause_classify", "risk_identify", "compliance_check", "modify_suggest"],
    "risk_scoring",
)

# 风险评分 → 报告生成
builder.add_edge("risk_scoring", "report_gen")

# 报告生成 → 结束
builder.add_edge("report_gen", END)

# 编译图
main_graph = builder.compile()