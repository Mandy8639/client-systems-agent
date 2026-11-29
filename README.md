# Client Systems Agent

A bounded multi-agent system that embeds agentic workflows into a fictional
client's operations — for each capability, **reuse** a shared platform
component, **extend** one, or **build** bespoke — proven by a measured eval,
served under cost / latency / quality budgets, with evals and observability
from day one.

Built for an Applied AI Engineer application. It is **not affiliated with
Resonance** and **not affiliated with any real manufacturer**. All data is
synthetic. The shared platform components are **reusable stubs** — see the
honesty section below.

## Live demo

https://mandy8639.github.io/client-systems-agent/ — the dashboard served from
GitHub Pages, running entirely in the browser from a frozen snapshot of the
real eval data (48/48, workflow decisions 12/12). Intake, publish, pause and
dreaming need the live API: run the FastAPI backend locally (see "Run it"
below). Nothing in the demo publishes or changes a real system.

## What it proves

The decision procedure, end to end: retrieval surfaces the right capability
record, the platform check applies one auditable rule to that capability's
facts, and the workflow draft carries the cost / latency / quality triple for
all three options under a budget-cap guardrail. The frozen eval scores the
agent's workflow decision against gold labels, so the decision quality is
measured, not asserted.

**Measured results (stub mode, $0.00):**

| Check | Result |
| --- | --- |
| Tests | 88/88 pass, ruff clean |
| Frozen eval | 48/48 pass — clean 12/12, misrouted 8/8, remediation 6/6, insufficient-evidence 6/6, fabrication 6/6, injection 6/6, pause 4/4 |
| Workflow decisions vs gold | 12/12 match (accuracy 1.0000) |
| False publishes / false holds | 0 / 0 |
| Human gates checked | 48/48 |
| Spend | $0.00 |
| Golden hash | `f3e507d0b46c3a3e790085a659f62d83ae36bdc546449ecc45c9d1d8ed23dc6a` |
| Retrieval, mean recall over the 12 clean cases (105-record corpus) | keyword 0.6667 / 0.6667, vector 1.0000 / 1.0000, hybrid 0.6667 / 0.6667 (recall@5 / recall@10) |

Retrieval is a measured head-to-head, not a claim: keyword is exact but blind
to synonym phrasing (it misses the four synonym-form cases — "bottleneck" as
"constraint", "maintenance" as "upkeep", "defect" as "fault", "shipment" as
"delivery"); the synonym-aware vector is the best single strategy; RRF hybrid
inherits keyword's failure on synonym queries, so it ties keyword here instead
of beating it.

## The decision rule

One deterministic rule, applied to the capability's corpus facts:

- **Reuse wins** when the shared platform component already covers at least
  80% of the workflow and its eval coverage is at least 70% — reuse without
  evals is how a client deployment regresses.
- **Extend wins** when the shared component covers at least 50% of the
  workflow and extending it costs at most 60% of building bespoke.
- **Build wins** otherwise — including the honest case where the shared
  component covers the workflow but extending it costs more than 60% of
  bespoke, and the case where coverage is below 50%.

The gold labels in the frozen eval are the same rule applied to the same
facts, so the eval proves the agent applies the procedure correctly end to
end (retrieval → platform check → decision), not that the rule itself is
sophisticated.

## The corpus: Aldervale Manufacturing Group (fictional)

A synthetic European manufacturer of industrial valves and pumps (plants in
Stuttgart, DE and Gdansk, PL; ~1,400 employees) — deliberately fictional, no
real client, no real company name reused. 105 governed records across four
plant areas (Production, Maintenance, Quality, Logistics): capability notes,
shift summaries, method notes and code snippets, each with a shared-platform
coverage figure, eval coverage, extend-vs-bespoke effort, and a cost /
latency / accuracy triple for all three options under a $0.50 per-run
budget-cap guardrail.

One deliberate trap is built in: `on_time_delivery` is defined two ways —
production defines on-time as shipped by the promised date (RN-PR-07),
logistics defines it as delivered by the promised date (RN-LO-03). A request
needing both definitions **pauses and defers to a human**.

## Architecture

Three sub-agents, one pipeline (Retriever → Analyst → Critic), two human gates:

- **Retriever** — `client_search`: governed capability records, best first,
  over keyword / vector / hybrid strategies.
- **Analyst** — `platform_check`: reuse-vs-extend-vs-build decision check
  (shared coverage, eval coverage, extend effort vs bespoke, budget cap,
  contraindications), then `workflow_draft`: the workflow draft with the
  cost / latency / quality triple for all three options, the budget-cap
  guardrail, and the monitoring / pause playbook.
- **Critic** — verifies the draft against the corpus before either gate.

**Exactly 3 MCP tools:** `client_search`, `platform_check`, `workflow_draft`.
**Exactly 2 human gates:** (1) approve the workflow draft; (2) approve the
workflow before simulated production. The agent never publishes, applies
a production change, or messages anyone on its own — gate 2 is an explicit
human confirmation, and simulated production carries drift flags and pause.

## Deployment tradeoffs (first-class)

Every decision carries a deterministic cost / latency / quality triple from
corpus facts. The dashboard's **Workflow decisions** tab shows the tradeoff
frontier per capability (Pareto-optimal options) and the $0.50 per-run
budget-cap guardrail; the **Eval & tradeoffs** tab shows the decision-accuracy
card alongside the frozen eval and the retrieval head-to-head.

## Run it

```bash
pip install -e .
uvicorn client_systems.api:app --reload   # http://localhost:8000
```

The React dashboard is served at `/` (committed `frontend/dist`; rebuild with
`npm ci && npm run build` in `frontend/` — the build reproduces `dist`
byte-for-byte).

```bash
python -m pytest -q          # 88 tests
python eval/build_golden.py  # regenerates the frozen 48-case set (byte-for-byte)
python eval/run_eval.py      # stub eval, writes eval/report.json
```

## Honesty

- **Synthetic data.** Aldervale Manufacturing Group is fictional. No real
  client, no real business documents, no real production metrics — simulated
  metrics are labelled simulated everywhere they appear.
- **Stub platform components.** There is no production shared platform behind
  this repo. The "shared components" are deterministic stubs with synthetic
  coverage and eval numbers. What the eval proves is the *decision
  procedure*, not a production deployment.
- **No affiliation.** No Resonance affiliation, no manufacturer affiliation, no
  salary or sponsorship claims.

## Repo layout

```
src/client_systems/ FastAPI backend, agent, tools, guardrail, retrieval, MCP server
eval/               build_golden.py (frozen 48-case set), run_eval.py, golden.json,
                    golden.sha256 (bare hash), report.json
frontend/           React dashboard (src/ + committed dist/)
tests/              88 tests
```
