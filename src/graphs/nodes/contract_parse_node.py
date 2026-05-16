"""
合同解析节点 - 从PDF提取全文
"""
import os
import json
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import ContractParseInput, ContractParseOutput
from utils.file.file import FileOps


def contract_parse_node(
    state: ContractParseInput,
    config: RunnableConfig,
    runtime: Runtime[Context],
) -> ContractParseOutput:
    """
    title: 合同解析
    desc: 从上传的PDF文件中提取全文文本内容
    integrations: FileOps
    """
    ctx = runtime.context

    # 使用 FileOps.extract_text 提取PDF全文
    full_text = FileOps.extract_text(state.contract_file)

    if not full_text or full_text.startswith("[FileOps Error]") or full_text.startswith("[解析失败"):
        raise ValueError(f"合同文件解析失败: {full_text}")

    return ContractParseOutput(full_text=full_text)