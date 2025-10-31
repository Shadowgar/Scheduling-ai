# Scheduling Intelligence System — Milestone Breakdown

## Phase 1 — Foundations

1. **Architecture Baseline**  
   *Deliverable*: Finalized `plan.md`, architecture sign-off.  
   *Test*: Stakeholder review approval.

2. **Service Scaffolding**  
   *Deliverable*: Python service modules for ingestion, preferences, policy context, scheduling, compliance, memory, workflow.  
   *Test*: `pytest backend/tests/test_workflow_stub.py` (new) verifying stub responses.

3. **API Contracts**  
   *Deliverable*: `/api/schedule/generate`, `/api/schedule/calloff`, `/api/schedule/:range`, `/api/preferences`, `/api/policies/upload`.  
   *Test*: `pytest backend/tests/test_api_contracts.py` hitting each endpoint.

## Phase 2 — Data Ingestion

4. **Excel Importer MVP**  
   *Deliverable*: Parser handling multi-sheet Excel, mapping to `HistoricShift`.  
   *Test*: Load sample Excel (>=2 years) and assert row counts + shift normalization.

5. **Officer Profile CRUD**  
   *Deliverable*: REST endpoints & UI for creating/updating officer preferences.  
   *Test*: Integration test ensuring preference changes propagate to schedule generation.

6. **Policy Ingestion & FAISS Index**  
   *Deliverable*: Persisted FAISS store, incremental updates, metadata sync.  
   *Test*: Upload policy, search keywords, confirm citation returned in schedule reasoning.

## Phase 3 — Reasoning & Compliance

7. **Schedule Generator Prototype**  
   *Deliverable*: Ollama prompt templates combining history, preferences, policies; stub replaced with real reasoning.  
   *Test*: Generate week schedule and manually validate coverage & rest intervals.

8. **Compliance Validator**  
   *Deliverable*: Rule engine verifying legal/union constraints, override workflow.  
   *Test*: Automated suite with representative violation cases.

9. **Supervisor Chat Memory**  
   *Deliverable*: Conversational endpoint with long-term memory persistence.  
   *Test*: Multi-turn conversation ensuring context retention across requests.

## Phase 4 — Frontend Experience

10. **Frontend Grid MVP**  
    *Deliverable*: React grid with day/week/month views and reasoning sidebar.  
    *Test*: Cypress UI test verifying schedule rendering + compliance badges.

11. **Supervisor Dashboard**  
    *Deliverable*: Controls for schedule generation, overrides, policy insights.  
    *Test*: Manual QA script verifying overrides update backend plan.

12. **Employee Portal & Preferences Form**  
    *Deliverable*: Read-only schedule view + preference submission.  
    *Test*: React Testing Library form submission hooking into `/api/preferences`.

## Phase 5 — Refinement & Deployment

13. **Ollama Reasoning Refinement**  
    *Deliverable*: Multi-step reasoning chain with failure fallbacks to ChatGPT API.  
    *Test*: Benchmark reasoning quality on historic schedules + policy compliance accuracy.

14. **Docker & DevOps Integration (Optional)**  
    *Deliverable*: Docker Compose orchestrating backend, frontend, PostgreSQL, Ollama, FAISS volume.  
    *Test*: `docker compose up` smoke test verifying end-to-end workflow.

15. **Compliance Reporting & Audit Trails**  
    *Deliverable*: Exportable reports summarizing decisions, violations, policy citations.  
    *Test*: Generate schedule, export PDF/CSV, ensure metadata matches database records.
