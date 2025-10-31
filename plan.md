# Scheduling Intelligence System — Architecture Plan

## 1. Architectural Overview

```mermaid
flowchart LR
    subgraph Data
        Excel[Historic Excel Ingestion]
        Prefs[Officer Preferences]
        Policies[Policy Docs]
    end

    Excel -->|Normalized shifts| DB[(PostgreSQL)]
    Prefs --> DB
    Policies -->|Text + embeddings| FAISS[(FAISS Index)]

    subgraph Backend
        API[(Flask API Layer)]
        Workflow[Scheduling Workflow]
        Reasoner[Ollama Reasoning]
        Compliance[Constraint Validator]
        Memory[Conversation Memory]
    end

    DB --> Workflow
    FAISS --> Workflow
    API --> Workflow
    Workflow --> Reasoner
    Workflow --> Compliance
    Workflow --> Memory
    Compliance --> API
    Workflow --> API

    subgraph Frontend
        UI[React Dashboard]
        EmployeeUI[Employee Portal]
        ChatUI[Supervisor Chat]
    end

    API <--> UI
    API <--> EmployeeUI
    API <--> ChatUI
```

## 2. Data Model Sketch

| Entity | Key Fields | Notes |
| --- | --- | --- |
| Officer | id, name, badge, rank, qualifications, employment status | Extends current `Employee` model with law enforcement specifics. |
| Preference | officer_id, preferred_shifts, preferred_days, days_off, max_hours_week, max_consecutive_shifts | Stored as structured JSON with revision history. |
| Shift | officer_id, start_time, end_time, shift_code, overtime_flag, source_document | Derived from normalized Excel import. |
| Assignment | schedule_id, shift_id, reasoning_trace, policy_citations | Links generated plan to persisted shifts and logs rationale. |
| Schedule | id, range_start, range_end, status, generated_by, compliance_score | Wraps multiple assignments and audit data. |
| PolicyDocument | filename, chunk_count, status, embedding_path | Existing table; expanded metadata for provenance. |
| PolicyChunk | document_id, chunk_text, embedding_vector | Already present, reused for FAISS. |
| ConversationMemory | id, supervisor_id, request_id, prompt, response, metadata | Stores dialogue context. |
| ExceptionLog | id, schedule_id, officer_id, policy_reference, resolution | Tracks compliance exceptions and overrides. |

## 3. Data Ingestion & Normalization Pipeline

1. **Upload**: Supervisors submit multi-year Excel sheets through `/api/excel/upload` (existing) or CLI batch job.
2. **Mapping**: Column mapper translates workbook tabs into canonical schema (date, shift code, officer label, notes).
3. **Normalization**: Create `HistoricShift` records, align to known officers using fuzzy matching, tag overtime and call-offs.
4. **Persistence**: Save to PostgreSQL with provenance metadata (file hash, ingestion batch).
5. **Feature Extraction**: Summaries per officer (avg hours, overtime frequency) cached for reasoning prompts.

## 4. Policy & RAG Flow with Ollama

```mermaid
sequenceDiagram
    participant API
    participant Workflow
    participant Policy as PolicyContextService
    participant FAISS
    participant Ollama

    API->>Workflow: schedule.generate(request)
    Workflow->>Policy: fetch(query terms)
    Policy->>FAISS: similarity search (n=8)
    FAISS-->>Policy: chunk payloads
    Policy-->>Workflow: PolicyContext (rules + citations)
    Workflow->>Ollama: structured prompt (history, preferences, policies)
    Ollama-->>Workflow: plan rationale + draft assignments
    Workflow->>API: ScheduleResponse (plan + reasoning trace)
```

## 5. Memory & Persistence Strategy

* **Short-term**: Redis or PostgreSQL-backed queue for recent chat turns (`MemoryStore`).
* **Long-term**: Persisted conversation summaries keyed by supervisor + schedule period.
* **Reasoning replay**: Every generated schedule stores the exact prompt, retrieved policy snippets, and Ollama response to support audits.

## 6. Backend Modules

* `services.ingestion.ExcelIngestor` — orchestrates workbook parsing, matches to officers.
* `services.preferences.OfficerProfileService` — merges employee records, preferences, availability.
* `services.policies.PolicyContextService` — queries FAISS for relevant policy rules.
* `services.scheduling.ScheduleGenerator` — calls `OllamaReasoner` to propose assignments.
* `services.compliance.ComplianceValidator` — rule-based checks (hours, rest periods, staffing ratios).
* `services.memory.MemoryStore` — stores interaction history for context aware chat.
* `services.workflow.SchedulingWorkflow` — high-level pipeline used by API routes.

## 7. API Contract Outline

| Endpoint | Request | Response |
| --- | --- | --- |
| `POST /api/schedule/generate` | `window`, optional `historic_files`, `policy_terms`, `overrides` | `ScheduleResponse` + reasoning narrative + compliance notes. |
| `POST /api/schedule/calloff` | `officer_name`, `date`, optional `policy_terms` | Updated `ScheduleResponse` covering the impacted day. |
| `GET /api/schedule/:range` | Range format `YYYY-MM-DD:YYYY-MM-DD` | Saved or on-demand generated schedule with trace. |
| `POST /api/policies/upload` | Multipart file | Document metadata + ingestion status (existing implementation). |
| `POST /api/preferences` | Officer ID + preference payload | Upserted preference record, updated reasoning cache. |

All responses include `workflow` summaries for audit trails and `violations` for any compliance issues.

## 8. Frontend Route Map & Component Hierarchy

* `/schedule` → `ScheduleCalendar` (existing) displays authoritative schedule data.
* `/ai-planner` → `SchedulingIntelligenceDashboard` (new) exposes generation workflow, reasoning trace, compliance cards.
* `/assistant` → Conversational UI tied to workflow memory.
* `/preferences` → Officer self-service form (read/write preferences).

Component tree for the planner:

```
SchedulingIntelligenceDashboard
├── ScheduleToolbar (select range, import historic files)
├── SchedulePreviewGrid (Excel-like grid w/ assignments)
├── ReasoningPanel (policy citations, narrative)
└── ComplianceReport (violations + export)
```

## 9. Security & Performance Considerations

* Enforce JWT scopes: supervisors only for schedule generation and overrides.
* Input validation with Pydantic models at API boundaries.
* Streaming Ollama responses for large schedules; fall back to ChatGPT when local model unavailable.
* Use background workers for heavy ingestion tasks with progress notifications (Celery or RQ).
* Cache FAISS search results for frequent policy lookups.
* Comprehensive audit logging for each generated assignment: officer id, policies cited, rationale text.

## 10. Testing Approach

* Pytest suites for each service: ingestion, preferences, policy retrieval, compliance, reasoning fallback.
* Contract tests for API endpoints ensuring consistent `ScheduleResponse` schema.
* Frontend React Testing Library coverage for planner interactions and compliance panel rendering.
* End-to-end smoke test: ingest sample Excel, upload policies, generate schedule, simulate call-off, assert compliance logging.
