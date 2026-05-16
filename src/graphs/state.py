"""
合同审查工作流 - 状态定义
包含全局状态、图出入参、7个节点独立出入参
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from utils.file.file import File


# ============================================================
# 全局状态（LangGraph 自动合并节点输出）
# ============================================================
class GlobalState(BaseModel):
    """全局过程状态"""
    contract_file: File = Field(default=None, description="上传的合同PDF文件")
    full_text: str = Field(default="", description="合同全文内容")
    clause_structure: dict = Field(default={}, description="条款分类结构")
    risk_points: list = Field(default=[], description="风险点列表")
    compliance_issues: list = Field(default=[], description="合规问题列表")
    suggestions: list = Field(default=[], description="修改建议列表")
    risk_score: float = Field(default=0.0, description="综合风险评分(0-100)")
    risk_level: str = Field(default="", description="风险等级")
    overall_assessment: str = Field(default="", description="总体评估")
    dimension_scores: dict = Field(default={}, description="各维度评分")
    negotiation_priority: list = Field(default=[], description="谈判优先级列表")
    report_url: str = Field(default="", description="审查报告PDF下载URL")


# ============================================================
# 图出入参
# ============================================================
class GraphInput(BaseModel):
    """工作流输入"""
    contract_file: File = Field(..., description="上传的合同PDF文件")


class GraphOutput(BaseModel):
    """工作流输出"""
    report_url: str = Field(..., description="审查报告PDF下载URL")
    risk_score: float = Field(..., description="综合风险评分(0-100)")
    risk_level: str = Field(..., description="风险等级：低风险/中风险/高风险")
    overall_assessment: str = Field(..., description="总体评估意见")


# ============================================================
# 节点① contract_parse - 合同解析
# ============================================================
class ContractParseInput(BaseModel):
    """合同解析节点输入"""
    contract_file: File = Field(..., description="上传的合同PDF文件")


class ContractParseOutput(BaseModel):
    """合同解析节点输出"""
    full_text: str = Field(..., description="合同全文内容")


# ============================================================
# 节点② clause_classify - 条款分类
# ============================================================
class ClauseClassifyInput(BaseModel):
    """条款分类节点输入"""
    full_text: str = Field(..., description="合同全文内容")


class ClauseClassifyOutput(BaseModel):
    """条款分类节点输出"""
    clause_structure: dict = Field(..., description="按类型归类的条款结构")


# ============================================================
# 节点③ risk_identify - 风险识别
# ============================================================
class RiskIdentifyInput(BaseModel):
    """风险识别节点输入"""
    full_text: str = Field(..., description="合同全文内容")


class RiskIdentifyOutput(BaseModel):
    """风险识别节点输出"""
    risk_points: list = Field(..., description="风险点列表（含严重等级）")


# ============================================================
# 节点④ compliance_check - 合规检查
# ============================================================
class ComplianceCheckInput(BaseModel):
    """合规检查节点输入"""
    full_text: str = Field(..., description="合同全文内容")


class ComplianceCheckOutput(BaseModel):
    """合规检查节点输出"""
    compliance_issues: list = Field(..., description="合规问题列表")


# ============================================================
# 节点⑤ modify_suggest - 修改建议
# ============================================================
class ModifySuggestInput(BaseModel):
    """修改建议节点输入"""
    full_text: str = Field(..., description="合同全文内容")


class ModifySuggestOutput(BaseModel):
    """修改建议节点输出"""
    suggestions: list = Field(..., description="修改建议列表")


# ============================================================
# 节点⑥ risk_scoring - 风险评分
# ============================================================
class RiskScoringInput(BaseModel):
    """风险评分节点输入"""
    clause_structure: dict = Field(..., description="条款分类结构")
    risk_points: list = Field(..., description="风险点列表")
    compliance_issues: list = Field(..., description="合规问题列表")
    suggestions: list = Field(..., description="修改建议列表")


class RiskScoringOutput(BaseModel):
    """风险评分节点输出"""
    risk_score: float = Field(..., description="综合风险评分(0-100)")
    risk_level: str = Field(..., description="风险等级：低风险/中风险/高风险")
    overall_assessment: str = Field(..., description="总体评估意见")
    dimension_scores: dict = Field(..., description="各维度评分")
    negotiation_priority: list = Field(..., description="谈判优先级列表")


# ============================================================
# 节点⑦ report_gen - 报告生成
# ============================================================
class ReportGenInput(BaseModel):
    """报告生成节点输入"""
    full_text: str = Field(..., description="合同全文内容")
    clause_structure: dict = Field(..., description="条款分类结构")
    risk_points: list = Field(..., description="风险点列表")
    compliance_issues: list = Field(..., description="合规问题列表")
    suggestions: list = Field(..., description="修改建议列表")
    risk_score: float = Field(..., description="综合风险评分")
    risk_level: str = Field(..., description="风险等级")
    overall_assessment: str = Field(..., description="总体评估意见")
    dimension_scores: dict = Field(..., description="各维度评分")
    negotiation_priority: list = Field(..., description="谈判优先级列表")


class ReportGenOutput(BaseModel):
    """报告生成节点输出"""
    report_url: str = Field(..., description="审查报告PDF下载URL")