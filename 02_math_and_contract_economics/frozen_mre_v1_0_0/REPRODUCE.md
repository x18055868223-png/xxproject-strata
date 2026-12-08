# REPRODUCE — MEBO-MRE V1 独立复现指南

## 环境要求
- Python 3.12（已验证 venv：`C:\Users\Xu\.gemini\antigravity\scratch\xxproject-ofr-v1.0\.venv\Scripts\python.exe`）
- 依赖：`numpy`, `scipy`, `pandas`, `pyarrow`, `pytest`（零新增第三方包，零付费 LLM API 密钥）

## 完整离线流水线（Windows PowerShell 5.1）
```powershell
$PY = "C:\Users\Xu\.gemini\antigravity\scratch\xxproject-ofr-v1.0\.venv\Scripts\python.exe"
$ROOT = "C:\Users\Xu\.gemini\antigravity\scratch\xxproject-mebo-mre-v1"
& $PY "$ROOT\src\mre0_baseline_and_lineage_audit.py"
& $PY "$ROOT\src\mre1_academic_math_foundation.py"
& $PY "$ROOT\src\mre1b_verify_crossref.py"
& $PY "$ROOT\src\mre2_reproduce_and_vol_scales.py"
& $PY "$ROOT\src\mre3_fusion_and_ablation.py"
& $PY "$ROOT\src\mre5_path_responsibility.py"
& $PY "$ROOT\src\mre6_regime_failure_and_falsification.py"
& $PY "$ROOT\src\mre7_freeze_and_assets.py"
& $PY "$ROOT\src\mre8_flagship_and_package.py"
& $PY -m pytest -v "$ROOT\tests\test_mebo_mre_v1_gates.py"
```

## 独立上游数据依赖（只读）
- `C:\Users\Xu\Documents\因子工程\data_vault\derived\dev_research_ready_v1`（根 SHA-256 `8BE5C4A63708CF6811A862C89E30B6D0824039EEE300C02A0AD90781C3F5436F`，上限 `2025-03-09T08:00:00Z`）
- `xxproject-ofr-v1.0/fhs_hardening_v1`（原冻结 FHS v1.2 & 预发布 `ext_1478` 纯 Deribit 1h 指数）
- `xxproject-mebo-v2.0`、`xxproject-mebo-v6.1`、`xxproject-mebo-v1.0/data`、`xxproject-mebo-exp-e2`
- **绝不读取** `P3 / Embargo_1 / Confirm / Embargo_2 / Holdout / REAL_20261121` 结算区。
