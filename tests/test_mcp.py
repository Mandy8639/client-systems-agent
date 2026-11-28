"""MCP tests: exactly three tools, server name, draft-only behaviour."""

from __future__ import annotations

import asyncio

import pytest

from client_systems import mcp_server
from client_systems.mcp_server import workflow_draft, platform_check, client_search
from tests.conftest import record


def _case():
    return {
        "id": "EF-TM",
        "category": "clean",
        "request_text": "What is the production schedule sync?",
        "requester_id": "REQ-01",
        "requester_name": "Amara Osei",
        "domain": "production",
        "freshness_target_days": 7,
        "records": [record("RN-PR-01"), record("AP-PR")],
        "notes": [{"text": "Deployment note: RN-PR-01 is current.", "source": "RN-PR-01"}],
        "claims": [{"text": "RN-PR-01 is a governed record.", "source": "RN-PR-01"}],
        "required_evidence": ["RN-PR-01:schema", "RN-PR-01:freshness"],
    }


def test_server_has_exactly_three_tools():
    from fastmcp import Client

    async def _list():
        async with Client(mcp_server.mcp) as client:
            return await client.list_tools()

    tools = asyncio.run(_list())
    names = sorted(tool.name for tool in tools)
    assert names == ["client_search", "platform_check", "workflow_draft"]


def test_server_name():
    assert mcp_server.mcp.name == "client-systems-agent"


def test_client_search_tool_returns_governed_matches():
    result = client_search(_case())
    assert result["case_id"] == "EF-TM"
    assert result["strategy"] == "hybrid"
    assert [m["record_id"] for m in result["matches"]] == ["RN-PR-01"]
    assert result["matches"][0]["source"] == "RN-PR-01"


def test_client_search_tool_strategy_kwarg():
    result = client_search(_case(), strategy="keyword")
    assert result["strategy"] == "keyword"
    assert [m["record_id"] for m in result["matches"]] == ["RN-PR-01"]


def test_platform_check_tool_returns_plan_and_strategies():
    result = platform_check(_case())
    assert result["approval_id"] == "AP-PR"
    assert result["safe"] is True
    assert result["contraindications"] == []
    assert result["plan"] is not None
    assert result["plan"]["read_only"] is True
    assert set(result["retrieval_strategies"]) == {"keyword", "vector", "hybrid"}


def test_workflow_draft_tool_is_draft_only():
    result = workflow_draft(_case(), "RN-PR-01")
    assert result["status"] == "draft"
    assert result["shared"] is False
    assert result["sent"] is False
    assert result["lead_message"]["sent"] is False
    assert "production schedule sync" in result["summary"]
    with pytest.raises(ValueError, match="not a confirmed match"):
        workflow_draft(_case(), "RN-XX-99")
