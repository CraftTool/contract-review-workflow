"""
风险识别节点 - 识别合同中的风险点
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
from graphs.state import RiskIdentifyInput, RiskIdentifyOutput


def risk_identify_node(
    state: RiskIdentifyInput,
    config: RunnableConfig,
    runtime: Runtime[Context],
) -> RiskIdentifyOutput:
    """
    title: 风险识别
    desc: 识别合同中的潜在法律风险点，评估严重等级并引用法律依据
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
    risk_points = []
    try:
        parsed = json.loads(text)
        risk_points = parsed.get("risk_points", [])
    except json.JSONDecodeError:
        json_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
        if json_match:
            try:
                parsed = json.loads(json_match.group(1))
                risk_points = parsed.get("risk_points", [])
            except json.JSONDecodeError:
                risk_points = []
        else:
            risk_points = []

    return RiskIdentifyOutput(risk_points=risk_points)