"""
风险评分节点 - 综合四路分析结果进行风险评分
"""
import os
import json
import re
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from graphs.state import RiskScoringInput, RiskScoringOutput


def risk_scoring_node(
    state: RiskScoringInput,
    config: RunnableConfig,
    runtime: Runtime[Context],
) -> RiskScoringOutput:
    """
    title: 风险评分
    desc: 综合条款分类、风险识别、合规检查和修改建议四路结果，进行综合风险评分
    integrations: 大语言模型
    """
    ctx = runtime.context

    # 读取LLM配置
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), config["metadata"]["llm_cfg"])
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg = json.load(fd)

    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")

    # 渲染用户提示词模板
    up_tpl = Template(up)
    user_prompt = up_tpl.render(
        clause_structure=json.dumps(state.clause_structure, ensure_ascii=False, indent=2),
        risk_points=json.dumps(state.risk_points, ensure_ascii=False, indent=2),
        compliance_issues=json.dumps(state.compliance_issues, ensure_ascii=False, indent=2),
        suggestions=json.dumps(state.suggestions, ensure_ascii=False, indent=2),
    )

    # 调用大模型（使用pro模型）
    client = LLMClient(ctx=ctx)
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt),
    ]
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-2-0-pro-260215"),
        temperature=llm_config.get("temperature", 0.2),
        top_p=llm_config.get("top_p", 0.2),
        max_completion_tokens=llm_config.get("max_completion_tokens", 8192),
    )

    # 解析响应内容
    resp_content = response.content
    if isinstance(resp_content, str):
        text = resp_content.strip()
    elif isinstance(resp_content, list):
        text_parts = [
            item.get("text", "")
            for item in resp_content
            if isinstance(item, dict) and item.get("type") == "text"
        ]
        text = " ".join(text_parts).strip()
    else:
        text = str(resp_content)

    # 提取JSON
    result = {}
    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        json_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
        if json_match:
            try:
                result = json.loads(json_match.group(1))
            except json.JSONDecodeError:
                result = {"raw": text, "error": "JSON解析失败"}
        else:
            result = {"raw": text, "error": "JSON解析失败"}

    return RiskScoringOutput(
        risk_score=result.get("risk_score", 50.0),
        risk_level=result.get("risk_level", "中风险"),
        overall_assessment=result.get("overall_assessment", ""),
        dimension_scores=result.get("dimension_scores", {}),
        negotiation_priority=result.get("negotiation_priority", []),
    )