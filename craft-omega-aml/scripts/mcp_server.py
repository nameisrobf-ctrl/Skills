#!/usr/bin/env python3
"""Zero-dependency stdio MCP server for C.R.A.F.T. OMEGA v2.0."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

# Locate craft-omega-v2 engine
ENGINE_ROOT = Path("/home/antigravity/craft-omega-v2")
if str(ENGINE_ROOT) not in sys.path:
    sys.path.insert(0, str(ENGINE_ROOT))

from craft_omega.engine import CraftOmegaEngine
from craft_omega.qa_validator import validate_data_integrity

ENGINE = CraftOmegaEngine()

TOOLS = [
    {
        "name": "lookup_typology",
        "description": "Retrieve the full forensic reference profile for a C.R.A.F.T. OMEGA v2.0 typology (T01-T40).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "typology_id": {
                    "type": "string",
                    "description": "Typology ID from T01 to T40 (e.g. T31, T32, T10)."
                }
            },
            "required": ["typology_id"],
        },
    },
    {
        "name": "get_scenario_questionnaire",
        "description": "Retrieve the 13-field adaptive investigation questionnaire for any scenario M01-T01..M08-T40.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "scenario_id": {
                    "type": "string",
                    "description": "Scenario ID in MXX-TYY format (e.g. M01-T31, M05-T10)."
                }
            },
            "required": ["scenario_id"],
        },
    },
    {
        "name": "evaluate_aml_case",
        "description": "Deterministically evaluate a C.R.A.F.T. OMEGA v2.0 investigation and return risk score, disposition, and parallel regulatory obligations.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "scenario_id": {"type": "string", "description": "Scenario ID (e.g. M01-T31)."},
                "answers": {
                    "type": "object",
                    "description": "Map of question_id to selected option code (e.g. {'M01-T31-Q01': 'A'}).",
                    "additionalProperties": {"type": "string"},
                },
                "case_id": {"type": "string", "description": "Optional external case identifier."},
            },
            "required": ["scenario_id", "answers"],
        },
    },
    {
        "name": "validate_craft_omega",
        "description": "Run the 15-Point QA Validator across all 40 typologies, 8 matrices, and 320 scenarios.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def handle_tool_call(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    if name == "lookup_typology":
        tid = args["typology_id"].upper()
        if tid not in ENGINE.typologies:
            return {"isError": True, "content": [{"type": "text", "text": f"Unknown typology_id: {tid}"}]}
        return {"content": [{"type": "text", "text": json.dumps(ENGINE.typologies[tid], indent=2)}]}

    if name == "get_scenario_questionnaire":
        sid = args["scenario_id"].upper()
        sc = ENGINE.get_scenario(sid)
        return {"content": [{"type": "text", "text": json.dumps(sc, indent=2)}]}

    if name == "evaluate_aml_case":
        res = ENGINE.evaluate_case(
            scenario_id=args["scenario_id"],
            answers=args["answers"],
            case_id=args.get("case_id"),
        )
        return {"content": [{"type": "text", "text": json.dumps(res.to_dict(), indent=2)}]}

    if name == "validate_craft_omega":
        ok, errs = validate_data_integrity(ENGINE.data_dir)
        payload = {
            "status": "PASS" if ok else "FAIL",
            "typologies": len(ENGINE.typologies),
            "matrices": len(ENGINE.matrices),
            "scenarios": len(ENGINE.questionnaires),
            "errors": errs[:20],
        }
        return {"content": [{"type": "text", "text": json.dumps(payload, indent=2)}]}

    return {"isError": True, "content": [{"type": "text", "text": f"Unknown tool: {name}"}]}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        req_id = req.get("id")
        method = req.get("method", "")

        if method == "initialize":
            resp = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "craft-omega-aml", "version": "2.0.0"},
                },
            }
        elif method == "tools/list":
            resp = {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
        elif method == "tools/call":
            params = req.get("params", {})
            result = handle_tool_call(params.get("name", ""), params.get("arguments", {}))
            resp = {"jsonrpc": "2.0", "id": req_id, "result": result}
        elif method == "notifications/initialized":
            continue
        else:
            resp = {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}

        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
