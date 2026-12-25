---
name: craft-omega-aml
description: Adaptive on-chain cryptocurrency AML alert risk mitigation and investigation
  intelligence system (C.R.A.F.T. OMEGA v2.0). Covers 40 validated typologies (9 Zero
  Tolerance), UTXO vs. ABM forensics, 8 investigation matrices, 320 scenarios, deterministic
  4-disposition scoring, and parallel OFAC/FinCEN/EU regulatory obligations.
risk: high
source: custom
date_added: 2026-12-25
license: Apache-2.0
---

# C.R.A.F.T. OMEGA v2.0 — Adaptive On-Chain AML Investigation Skill

Use this skill when triaging, investigating, or building tooling for on-chain cryptocurrency AML/BSA alerts across UTXO (`M01`–`M04`) and Account-Based Model (`M05`–`M08`) blockchains.

## Core Architectural Rules
1. **40 Verbatim Typologies (`T01`–`T40`)**: Never merge, split, or rename typologies. Preserve all 9 `[ZT]` designations (`T04`, `T10`, `T16`, `T31`, `T32`, `T33`, `T37`, `T38`, `T39`).
2. **Hop-Count Non-Dismissal**: Never dismiss an alert solely on hop count (`Hop >= N`). Evaluate Attribution Confidence, Continuity of Control & Timing, Intermediary Economic Role, and Proportional Value Materiality (Haircut vs. Poison).
3. **Model-Specific Forensics**:
   - **UTXO (`M01`–`M04`)**: CIOH/change output checks, dust floors (`546` P2PKH / `294` P2WPKH / `330` P2WSH/P2TR sats), CoinJoin/PayJoin/Lightning/batching filters.
   - **ABM (`M05`–`M08`)**: Archive-node `callTracer`/`prestateTracer`, canonical token checksums (address poisoning), `ERC-4337` `UserOperation.sender`, `EIP-7702` (`0xef0100`), gas/nonce & Victor (2020) deposit-address forwarding.
4. **Parallel Regulatory Separation**: Internal dispositions (`Unreviewed`, `In Review/Active RFI`, `Dismissed: No Material Connection`, `Flagged for SAR Review`) never delay non-discretionary OFAC 10-day blocking/reporting, FinCEN Sec. 311/9714, EU 20th Sanctions Package (Reg. 2026/506 Art. 5bb), or NCMEC/LE escalations.

## MCP Server (`scripts/mcp_server.py`)
Run the stdio MCP server:
```bash
python3 scripts/mcp_server.py
```

### Available MCP Tools
- `lookup_typology`: Retrieve full forensic profile for `T01`–`T40`.
- `get_scenario_questionnaire`: Retrieve the 13-field adaptive questionnaire for `M01-T01`..`M08-T40`.
- `evaluate_aml_case`: Deterministically score answers and output canonical disposition + parallel regulatory obligations.
- `validate_craft_omega`: Run the 15-Point QA Validator across all 320 scenarios.
