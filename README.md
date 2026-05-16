# 合同审查与风险报告工作流

上传合同PDF文件，自动进行 **4路并行分析**（条款分类、风险识别、合规检查、修改建议），综合风险评分并生成审查报告PDF。

## 工作流架构

```
contract_parse (PDF全文提取)
    │
    ├──→ clause_classify (条款分类) ──┐
    ├──→ risk_identify (风险识别)    ├── 4路并行
    ├──→ compliance_check (合规检查) │
    └──→ modify_suggest (修改建议)   ──┘
         │
         ▼
    risk_scoring (综合评分 - Pro模型)
         │
         ▼
    report_gen (PDF报告生成)
```

## 输入/输出

| 项目 | 说明 |
|------|------|
| **输入** | 合同PDF文件（File类型） |
| **输出** | 审查报告PDF下载URL、风险评分(0-100)、风险等级、总体评估 |

## 节点说明

| 节点 | 类型 | 模型 | 功能 |
|------|------|------|------|
| contract_parse | Task | - | 从PDF提取全文文本 |
| clause_classify | Agent | doubao-seed-2-0-lite | 按类型归类合同条款 |
| risk_identify | Agent | doubao-seed-2-0-lite | 识别风险点+严重等级 |
| compliance_check | Agent | doubao-seed-2-0-lite | 合规性审查+法规对照 |
| modify_suggest | Agent | doubao-seed-2-0-lite | 生成修改建议方案 |
| risk_scoring | Agent | doubao-seed-2-0-pro | 综合评分+风险等级 |
| report_gen | Task | - | 生成审查报告PDF |

## 本地运行

### 运行流程
```bash
bash scripts/local_run.sh -m flow
```

### 运行节点
```bash
bash scripts/local_run.sh -m node -n node_name
```

## 启动HTTP服务
```bash
bash scripts/http_run.sh -m http -p 5000
```

