## 项目概述
- **名称**: 合同审查与风险报告工作流
- **功能**: 上传合同PDF文件，自动进行条款分类、风险识别、合规检查、修改建议4路并行分析，综合风险评分并生成审查报告PDF

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| contract_parse | `nodes/contract_parse_node.py` | task | 从PDF提取全文文本 | - | - |
| clause_classify | `nodes/clause_classify_node.py` | agent | 按类型归类合同条款 | - | `config/clause_classify_llm_cfg.json` |
| risk_identify | `nodes/risk_identify_node.py` | agent | 识别风险点+严重等级 | - | `config/risk_identify_llm_cfg.json` |
| compliance_check | `nodes/compliance_check_node.py` | agent | 合规性审查+法规对照 | - | `config/compliance_check_llm_cfg.json` |
| modify_suggest | `nodes/modify_suggest_node.py` | agent | 生成修改建议方案 | - | `config/modify_suggest_llm_cfg.json` |
| risk_scoring | `nodes/risk_scoring_node.py` | agent | 综合评分+风险等级 | - | `config/risk_scoring_llm_cfg.json` |
| report_gen | `nodes/report_gen_node.py` | task | 生成审查报告PDF | - | - |

**类型说明**: task(task节点) / agent(大模型) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 子图清单
无子图（所有逻辑在主图中实现）

## 技能使用
- 节点`contract_parse`使用FileOps提取PDF文本
- 节点`clause_classify`使用大语言模型（doubao-seed-2-0-lite-260215）
- 节点`risk_identify`使用大语言模型（doubao-seed-2-0-lite-260215）
- 节点`compliance_check`使用大语言模型（doubao-seed-2-0-lite-260215）
- 节点`modify_suggest`使用大语言模型（doubao-seed-2-0-lite-260215）
- 节点`risk_scoring`使用大语言模型（doubao-seed-2-0-pro-260215）
- 节点`report_gen`使用文档生成技能（PDF）

## 并行架构
```
contract_parse
    │
    ├──→ clause_classify ──┐
    ├──→ risk_identify    ├── 4路并行，互不依赖
    ├──→ compliance_check │
    └──→ modify_suggest   ──┘
         │         │         │         │
         └─────────┼─────────┼─────────┘
                   ▼
            risk_scoring
                   │
                   ▼
            report_gen
```