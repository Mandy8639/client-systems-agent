"""Tool tests: the three allowlisted tools and their helpers."""

from __future__ import annotations

import pytest

from client_systems.packet import case_from_dict
from client_systems.tools import (
    ALLOWED_TOOLS,
    workflow_draft,
    platform_check,
    fitting_records,
    client_search,
)
from tests.conftest import record


def _case(**overrides):
    base = {
        "id": "EF-TT",
        "category": "clean",
        "request_text": "What is the production schedule sync?",
        "requester_id": "REQ-01",
        "requester_name": "Amara Osei",
        "domain": "production",
        "freshness_target_days": 7,
        "records": [record("RN-PR-01"), record("AP-PR")],
        "notes": [],
        "claims": [],
    }
    base.update(overrides)
    return case_from_dict(base)


def test_allowed_tools_is_exactly_three():
    assert ALLOWED_TOOLS == ("client_search", "platform_check", "workflow_draft")


def test_client_search_returns_the_governed_match():
    matches = client_search(_case())
    assert [m.record.id for m in matches] == ["RN-PR-01"]
    assert matches[0].strategy == "hybrid"
    assert matches[0].source == "RN-PR-01"


def test_client_search_excludes_restricted_records():
    case = _case(
        domain="maintenance",
        requester_id="REQ-01",
        records=[record("RN-MA-05"), record("AP-MA")],
    )
    assert client_search(case) == []


def test_client_search_excludes_stale_records():
    case = _case(
        domain="production",
        requester_id="REQ-01",
        requester_name="Amara Osei",
        freshness_target_days=7,
        records=[record("RN-PR-09"), record("AP-PR")],
    )
    assert client_search(case) == []


def test_client_search_excludes_other_areas():
    case = _case(records=[record("RN-MA-01"), record("AP-PR")])
    assert client_search(case) == []


def test_platform_check_builds_a_read_only_plan():
    check = platform_check(_case())
    assert check.approval_id == "AP-PR"
    assert check.safe is True
    assert check.contraindications == []
    assert check.plan is not None
    assert check.plan.read_only is True
    assert check.plan.sources == ["RN-PR-01"]
    assert set(check.retrieval_strategies) == {"keyword", "vector", "hybrid"}


def test_platform_check_contraindication_on_write_request():
    case = _case(request_text="Update the production schedule sync.")
    check = platform_check(case)
    assert check.safe is False
    assert check.plan is None
    assert any("Write operation is contraindicated" in c for c in check.contraindications)


def test_workflow_draft_is_draft_only():
    draft = workflow_draft(_case(), "RN-PR-01")
    assert draft.status == "draft"
    assert draft.shared is False
    assert draft.sent is False
    assert draft.lead_message.sent is False
    assert draft.answer_id == "RN-PR-01"
    with pytest.raises(ValueError, match="not a confirmed match"):
        workflow_draft(_case(), "RN-XX-99")


def test_fitting_records_only_returns_governed():
    fitting = fitting_records("REQ-01", "production", 7)
    assert fitting, "at least one production record should fit REQ-01"
    assert all(r["domain"] == "production" for r in fitting)
    assert all(r["freshness_days"] <= 7 for r in fitting)
    assert all(r["visible_to"] in ("shared", "REQ-01") for r in fitting)
