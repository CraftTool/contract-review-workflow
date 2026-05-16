"""
合规检查节点 - 检查合同条款的合规性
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
from graphs.state import ComplianceCheckInput, ComplianceCheckOutput


def compliance_check_node(
    state: ComplianceCheckInput,
    config: RunnableConfig,
    runtime: Runtime[Context],
) -> ComplianceCheckOutput:
    """
    title: 合规检查
    desc: 对照法律法规检查合同条款的合规性，指出不合规或待确认的问题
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
    user_prompt = up_tpl.render(full_text=state.full_text)

    # 调用大模型
    client = LLMClient(ctx=ctx)
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt),
    ]
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-2-0-lite-260215"),
        temperature=llm_config.get("temperature", 0.1),
        top_p=llm_config.get("top_p", 0.1),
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
    compliance_issues = []
    try:
        parsed = json.loads(text)
        compliance_issues = parsed.get("compliance_issues", [])
    except json.JSONDecodeError:
        json_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
        if json_match:
            try:
                parsed = json.loads(json_match.group(1))
                compliance_issues = parsed.get("compliance_issues", [])
            except json.JSONDecodeError:
                compliance_issues = []
        else:
            compliance_issues = []

    return ComplianceCheckOutput(compliance_issues=compliance_issues)