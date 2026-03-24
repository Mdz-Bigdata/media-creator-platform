# Media Creator Platform Design Spec

## Overview

This product will be delivered in three sequential sub-projects within one repository and one product system:

1. **Creator MVP** — a complete runnable workflow for multi-platform video import, transcription, tagging, secondary creation, auto-composition, timeline editing, export, and publishing.
2. **Capability Merge** — deep integration of AIcut and AiToEarn core capabilities into the unified platform.
3. **Platform Core** — platformization of architecture, domain boundaries, operations, and high-craft frontend system.

The implementation order is fixed:

- First complete sub-project A
- Then complete sub-project B
- Finally complete sub-project C

The first delivery target is not a demo shell. It is a usable team-oriented content creation platform with a complete frontend and backend workflow.

## Product Goals

The platform must support:

- Importing video content from Douyin, Kuaishou, Bilibili, and YouTube
- Importing content from public links, authorized accounts, and user-provided credentials where legitimately authorized by the user
- Extracting media, metadata, transcript text, and core tags
- Using extracted tags and transcript-derived knowledge to generate secondary content
- Generating copy, images, voice, and video outputs
- Producing finished videos in two ways:
  - one-click automatic composition
  - timeline-based manual refinement
- Supporting team collaboration, fine-grained permissions, model configuration, and publish workflows
- Running locally through Docker while remaining deployable to cloud infrastructure

## Compliance Boundary

The platform must be optimized for operational efficiency without implementing illegal bypass or evasion flows.

Allowed product flows:

- User-provided public links
- User-uploaded local media
- User-authorized accounts
- User-provided lawful credentials such as cookies or tokens under explicit user control
- Publishing through authorized channels

The system must not be designed around bypassing platform access controls, copyright restrictions, login restrictions, or anti-abuse protections.

## Compliance Enforcement

Compliance rules must be enforceable in the product and backend, not only documented as policy.

### Allowed authentication modes by platform for Stage 1

- **Douyin:** public_link, cookie, account_token
- **Kuaishou:** public_link, cookie, account_token
- **Bilibili:** public_link, cookie, oauth, account_token
- **YouTube:** public_link, oauth, account_token
- **Local upload:** direct file upload only

### Explicitly prohibited scenarios

- bypassing paywalls, private content protections, geo restrictions, or login gates not explicitly authorized by the user
- storing raw credentials in plaintext files, database columns, or logs
- replaying user credentials outside the declared team scope
- publishing through channels not explicitly connected and approved by the team
- running ingestion when required consent, ownership, or credential scope is missing

### Mandatory preflight validator before ingestion or publish

Before a SourceImport or PublishJob begins, the backend must run a preflight validator that checks:

- requested platform is supported
- chosen auth mode is allowed for that platform
- credential scope belongs to the requesting team
- acting user has the required permission
- consent record exists for user-supplied credential use
- import or publish payload passes policy checks

If any check fails, the job must be rejected before media fetch or publish execution starts.

### Consent and audit requirements

For any credential-backed import or publish action, the system must record:

- who supplied or approved the credential
- when it was supplied or approved
- which team owns it
- which platforms and operations it may be used for
- when it was last used

All credential-backed ingestion and publishing actions must emit immutable audit events.

## Delivery Strategy

### Recommended Strategy

Use an **A+ strategy**:

- Deliver in MVP-first order
- Design boundaries as if the system were already a platform
- Build the frontend with a distinctive high-quality workbench experience from the beginning

This strategy combines:

- the speed and validation benefits of MVP-first delivery
- the modular architecture benefits of platform-oriented decomposition
- the product feel and usability benefits of a polished creative workspace

## Architecture Summary

### Backend

The system should converge on **FastAPI as the unified backend**.

Core backend layers:

- **API Gateway / BFF:** FastAPI
- **Async task execution:** Celery with Redis as the Stage 1 worker stack
- **Database:** PostgreSQL
- **Primary local development storage:** local filesystem abstraction
- **Cloud-compatible object storage:** S3 / MinIO-compatible adapter
- **Media processing:** FFmpeg, yt-dlp, ASR/transcript services, subtitle parsers
- **AI model access:** unified provider gateway
- **Editing / composition services:** AIcut-derived engine capabilities integrated as editing-domain services

### Frontend

Use **React + Vite + TypeScript** as the frontend stack.

The frontend should be reorganized into a creative workbench architecture rather than a generic admin panel.

Primary workbench areas:

- Workspace dashboard
- Project center
- Import console
- Transcript and tag analysis console
- Secondary-creation generation console
- Timeline editing console
- Team and permission console
- Model center
- Publishing console

### Deployment

The platform must support both:

- **Local Docker-based startup** for development and validation
- **Cloud deployment architecture** for future production readiness

Cloud architecture must assume:

- separated frontend/backend services
- PostgreSQL
- Redis
- local storage abstraction with switchable S3/MinIO backing
- background workers

## Frontend Design Direction

### Design Name

**Cinematic Ops Console**

### Design Intent

The UI should feel like a film-editing control room fused with an AI creation command center rather than a generic SaaS dashboard.

### Key qualities

- dark cinematic base tone
- high-contrast accent lighting
- strong typographic hierarchy
- asymmetrical panel composition
- timeline and generation-flow-driven information architecture
- clear project-centered workbench layout

### Memorable differentiation anchor

The primary identity anchor is a **three-axis workbench layout**:

- central creation canvas
- right-side AI generation flow panel
- bottom timeline and render surface

Even without branding, the interface should remain recognizable as this specific product.

## Modular System Decomposition

The system should be decomposed into the following modules.

### 1. Identity & Access

Responsibilities:

- registration and login
- team spaces
- member invitations
- role model plus fine-grained permission grants
- ownership and control of API tokens, platform credentials, and model secrets

### 2. Source Ingestion

Responsibilities:

- Douyin / Kuaishou / Bilibili / YouTube link import
- local upload import
- authorized account import
- cookie / credential-based import under user control
- extraction of metadata, original media, subtitles, and audio

This module only normalizes external content into internal assets. It does not own downstream generation logic.

### 3. Asset & Knowledge Layer

Responsibilities:

- original media assets
- extracted audio assets
- transcripts
- subtitle tracks
- extracted tags
- topic summaries
- audience / tone / style clues
- reusable knowledge cards and script seeds

This layer is the bridge between raw imported content and downstream generation.

### 4. AI Generation Hub

Responsibilities:

- copy generation
- title generation
- tag expansion
- image generation
- voice generation
- video generation
- prompt template management
- multi-model routing and execution

This module must depend on provider abstractions, not direct vendor coupling.

### 5. Composition Engine

Responsibilities:

- one-click automatic composition
- template-driven assembly
- clip combination
- subtitle overlay
- image / voice / music composition
- creation of draft videos
- handoff into timeline editing

This module produces a draft composition suitable for direct export or editing.

### 6. Timeline Editing

Responsibilities:

- multi-track editing timeline
- subtitle editing
- trim and rearrangement
- media replacement
- audio adjustment
- snapshot / undo / version history
- export of final video

Stage 1 should include the minimum practical editing surface. Stage 2 should deepen AIcut integration.

### 7. Publishing & Distribution

Responsibilities:

- managed platform channels
- publish jobs
- publish history
- media-to-platform payload preparation
- status tracking
- multi-platform distribution

Stage 1 may implement a basic publish workflow. Stage 2 should strengthen channel and account management.

### 8. Ops Console

Responsibilities:

- model center
- secret and key management
- quota and usage control
- storage configuration
- platform credential configuration
- queue and task monitoring
- audit logs
- team and permission management

## Secrets and Credential Handling

All secrets and credentials referenced by `credential_ref`, `api_key_ref`, and `auth_ref` must be managed by a dedicated secrets subsystem.

Stage 1 requirements:

- use vault-style secret storage abstraction with encryption at rest
- use envelope encryption for persisted secret material
- never store raw secrets in normal relational tables
- never expose raw secrets in API responses, task payloads, or logs
- retrieve secrets only through short-lived server-side access paths
- require rotation support for team model keys and platform credentials
- record all secret create, update, rotate, revoke, and use events in AuditLog
- allow break-glass admin access only through explicit audited flows

## System Data Flow

### Main creative loop

Imported content
→ normalized assets
→ transcript / tags / knowledge extraction
→ copy / image / voice / video generation
→ automatic composition draft
→ timeline refinement
→ export
→ publish

### Collaboration loop

Team space
→ projects
→ asset access
→ task access
→ model access
→ publish access

### Administration loop

Admin configures models, storage, and channels
→ members consume those capabilities from the workbench
→ all critical actions are recorded in audit logs

## Stage 1 Boundary Definition

Stage 1 must remain a complete workflow but avoid unnecessary deep platform complexity.

### Stage 1 must include

- four-platform import support: Douyin, Kuaishou, Bilibili, YouTube
- media and metadata extraction
- transcription
- core tag extraction
- copy generation
- image generation
- voice generation
- video generation
- one-click automatic composition
- basic timeline refinement
- team support
- fine-grained permissions
- enterprise-style model center
- storage configuration
- local Docker startup
- cloud deployment architecture path

### Stage 1 should not yet include heavy complexity such as

- deep real-time collaborative editing
- advanced asset review pipelines
- full billing / subscription systems
- sophisticated channel matrix operations
- heavy growth experimentation systems

## Service Levels and Runtime Targets

Stage 1 must define concrete runtime targets to keep the async-heavy architecture implementable and observable.

### Stage 1 SLO targets

- import request acceptance: p95 under 2 seconds
- generation request acceptance: p95 under 2 seconds
- initial task visibility in UI after submission: under 3 seconds
- transcript job completion for short-form media under 15 minutes at p95
- auto-composition draft completion after all upstream assets are ready: under 10 minutes at p95
- render queue wait time in healthy state: under 5 minutes at p95
- publish success rate for valid authorized requests: at least 98%
- failed async jobs without surfaced error state: 0 tolerated

### Alert thresholds

- worker queue backlog over agreed threshold for 10 minutes
- import failure rate above 5% over 15 minutes
- generation failure rate above 5% over 15 minutes
- render failure rate above 3% over 15 minutes
- publish failure rate above 2% over 15 minutes
- missing progress heartbeat for active task over 2 minutes

## Domain Model Design

The domain model should be organized into eight major areas.

### 1. User and Team Domain

#### User
Key fields:
- id
- email / phone
- password_hash / auth_provider
- profile
- status
- last_login_at

#### Team
Key fields:
- id
- name
- slug
- owner_user_id
- plan_type
- storage_strategy
- default_model_policy

#### TeamMembership
Key fields:
- id
- team_id
- user_id
- role
- status

#### PermissionGrant
Key fields:
- id
- subject_type (user / role)
- subject_id
- team_id
- permission_key
- effect (allow / deny)

This supports base roles plus permission-point overrides.

### 2. Project and Workspace Domain

#### Project
Key fields:
- id
- team_id
- name
- description
- status
- created_by
- source_type
- cover_asset_id
- current_draft_id

#### ProjectMember
Key fields:
- id
- project_id
- user_id
- project_role

#### WorkspaceSnapshot
Key fields:
- id
- project_id
- snapshot_type
- payload_ref
- created_by

This is a natural future integration point for AIcut snapshot capabilities.

### 3. Content Ingestion Domain

#### SourceConnection
Key fields:
- id
- team_id
- platform (douyin / kuaishou / bilibili / youtube)
- auth_mode (public_link / cookie / oauth / account_token)
- credential_ref
- status

#### CredentialConsent
Key fields:
- id
- team_id
- credential_ref
- granted_by_user_id
- granted_to_subject_type (user / role / team)
- granted_to_subject_id
- allowed_platforms_json
- allowed_operations_json
- expires_at
- revoked_at
- created_at

#### CredentialScopeGrant
Key fields:
- id
- team_id
- credential_ref
- platform
- operation_type (import / publish / refresh)
- scope_key
- created_by
- expires_at
- revoked_at

Preflight validators for credential-backed operations must read CredentialConsent and CredentialScopeGrant directly before a task is accepted.

#### SourceImport
Key fields:
- id
- team_id
- project_id
- platform
- source_url
- source_connection_id
- import_mode
- status
- external_content_id
- raw_metadata

#### ImportedMedia
Key fields:
- id
- source_import_id
- media_type (video / audio / image / subtitle)
- storage_ref
- duration_ms
- format
- metadata

### 4. Asset and Knowledge Domain

#### Asset
Key fields:
- id
- team_id
- project_id
- asset_type (video / audio / image / transcript / subtitle / script / voice / render)
- title
- storage_ref
- preview_ref
- metadata
- created_by

#### Transcript
Key fields:
- id
- asset_id
- language
- full_text
- segments_json
- speaker_info
- confidence

#### TagSet
Key fields:
- id
- project_id
- source_asset_id
- tags_json
- topics_json
- keywords_json
- summary

#### KnowledgeCard
Key fields:
- id
- project_id
- source_asset_id
- title
- hook
- key_points
- tone
- audience
- metadata

These structures prevent all generation logic from depending directly on raw transcript blobs.

### 5. AI Generation Domain

#### ModelProvider
Key fields:
- id
- provider_key
- display_name
- type (llm / image / voice / video)

#### TeamModelConfig
Key fields:
- id
- team_id
- provider_id
- model_name
- api_key_ref
- endpoint
- capabilities_json
- is_default
- quota_policy

#### GenerationJob
Key fields:
- id
- team_id
- project_id
- job_type (copy / image / voice / video / tags / summary)
- input_ref
- model_config_id
- status
- created_by
- result_ref
- error_message

#### PromptTemplate
Key fields:
- id
- team_id
- template_type
- name
- content
- variables_schema

This supports the requested enterprise-style model center.

### 6. Composition and Editing Domain

#### CompositionDraft
Key fields:
- id
- project_id
- based_on_asset_id
- script_asset_id
- voice_asset_id
- visual_assets_json
- timeline_data
- status

#### TimelineProject
Key fields:
- id
- project_id
- draft_id
- engine_type
- timeline_json
- version
- last_edited_by

#### TimelineSnapshot
Key fields:
- id
- timeline_project_id
- snapshot_ref
- note
- created_by

#### RenderJob
Key fields:
- id
- project_id
- timeline_project_id
- output_asset_id
- status
- progress
- render_config
- error_message

This is the domain region that will absorb AIcut editing depth over time.

### 7. Publishing Domain

#### PublishChannel
Key fields:
- id
- team_id
- platform
- auth_ref
- account_name
- status

#### PublishJob
Key fields:
- id
- team_id
- project_id
- render_asset_id
- publish_channel_id
- caption_asset_id
- tags_json
- status
- platform_post_id
- scheduled_at
- published_at

#### PublishRecord
Key fields:
- id
- publish_job_id
- response_payload
- metrics_payload
- created_by

### 8. Platform Operations Domain

#### StorageConfig
Key fields:
- id
- team_id
- driver (local / s3 / minio)
- bucket
- endpoint
- credential_ref
- is_default

#### TaskExecution
TaskExecution is the canonical orchestration record for all long-running backend work.

Key fields:
- id
- team_id
- project_id
- task_type
- status
- progress
- payload_ref
- started_at
- finished_at
- retry_count
- idempotency_key
- correlation_id
- error_code
- error_detail_ref

Domain-specific jobs such as GenerationJob, RenderJob, PublishJob, and SourceImport track business meaning and durable references, while TaskExecution is the single source of truth for execution lifecycle, worker ownership, retry state, heartbeat visibility, and progress tracking.

#### AuditLog
Key fields:
- id
- team_id
- actor_user_id
- action
- resource_type
- resource_id
- metadata
- created_at

## Lifecycle and State Machines

Status-bearing entities must use explicit state machines.

### TaskExecution states
- `queued`
- `running`
- `succeeded`
- `failed_retryable`
- `failed_terminal`
- `cancelled`
- `timed_out`

Legal transitions:
- `queued -> running`
- `running -> succeeded`
- `running -> failed_retryable`
- `running -> failed_terminal`
- `running -> cancelled`
- `running -> timed_out`
- `failed_retryable -> queued` through explicit retry scheduling

Worker heartbeat and timeout rules:
- running tasks must emit heartbeats on a fixed interval
- missing heartbeat beyond timeout threshold moves the task to `timed_out`
- retry scheduling increments `retry_count` and preserves `idempotency_key`
- terminal states are immutable except through explicit admin repair flows

### SourceImport states
- `draft` → created but not submitted
- `queued` → accepted and waiting for worker pickup
- `fetching_metadata`
- `fetching_media`
- `normalizing_assets`
- `analyzing`
- `completed`
- `failed_retryable`
- `failed_terminal`
- `cancelled`

### GenerationJob states
- `draft`
- `queued`
- `running`
- `completed`
- `failed_retryable`
- `failed_terminal`
- `cancelled`

### RenderJob states
- `queued`
- `preparing`
- `rendering`
- `packaging`
- `completed`
- `failed_retryable`
- `failed_terminal`
- `cancelled`

### PublishJob states
- `queued`
- `validating`
- `uploading`
- `publishing`
- `completed`
- `failed_retryable`
- `failed_terminal`
- `cancelled`

### Project states
- `draft`
- `active`
- `paused`
- `archived`
- `deleted`

### Retry and idempotency contract

- TaskExecution owns retry count, heartbeat, progress, and terminal execution state
- domain jobs and SourceImport must hold references to the current TaskExecution record
- retryable failures may be retried with the same idempotency key when safe
- terminal failures require user or admin intervention before re-queue
- external publish and credential-backed operations must be idempotency-protected

## Authorization Resolution

Team-level permissions and project membership must resolve in a deterministic order.

Evaluation order:

1. confirm user belongs to the team and account is active
2. apply explicit deny grants first
3. apply explicit allow grants at the user level
4. apply role-derived team permissions
5. apply project membership and project-role constraints
6. deny by default if no rule grants access

Project membership can narrow access further than team access, but cannot elevate beyond denied team-level permissions.

Minimum Stage 1 permission keys:

- `team.manage`
- `project.create`
- `project.view`
- `project.edit`
- `asset.import`
- `asset.view`
- `transcript.run`
- `generation.run`
- `timeline.edit`
- `render.run`
- `publish.run`
- `channel.manage`
- `model.manage`
- `storage.manage`
- `audit.view`

## Composition and Timeline Ownership

CompositionDraft and TimelineProject must not duplicate ownership of the editable timeline.

- CompositionDraft stores the composition recipe, selected inputs, generated arrangement hints, and auto-composition output references
- TimelineProject owns the editable track graph and all subsequent manual editing state
- handoff from CompositionDraft to TimelineProject is one-way through explicit draft materialization
- once materialized into TimelineProject, editing changes must not write back into CompositionDraft timeline fields

## Data Lifecycle and Retention

Stage 1 must define lifecycle rules by data class.

- secrets and credentials: retained until revoked or rotated, never returned in raw form, usage retained in immutable audit logs
- audit logs: append-only, immutable, retained per deployment policy with no silent deletion path
- source media and derived assets: soft-delete first, hard-delete through background purge workflow
- transcripts, tags, and knowledge cards: deleted with project purge unless policy requires retention
- renders and publish records: retained until project deletion or explicit archival policy
- deleted projects: move to soft-deleted state before irreversible purge

## API Contract Conventions

All Stage 1 APIs must use a consistent response envelope.

Success response shape:
- `success: true`
- `data: <payload>`
- `error: null`
- `meta: { correlation_id, pagination? }`

Error response shape:
- `success: false`
- `data: null`
- `error: { code, message, retryable, details? }`
- `meta: { correlation_id }`

Additional API requirements:

- include correlation IDs in all API responses and async task records
- use versioned routes under `/api/v1`
- paginate list endpoints consistently
- never expose raw secret material or internal stack traces in API errors

### Idempotency protocol for mutating async endpoints

All mutating async endpoints that create imports, generation jobs, render jobs, or publish jobs must support an idempotency protocol.

Requirements:

- client sends `Idempotency-Key` header
- deduplication scope is `team_id + route + idempotency_key`
- idempotency records must persist for at least 24 hours
- replay of the same request with the same normalized request fingerprint returns the original accepted or completed response
- replay with the same key but different normalized request fingerprint returns `409 Conflict`
- idempotency records must reference the created business record and TaskExecution
- cleanup of expired idempotency records must run as scheduled maintenance

## Observability Requirements

Stage 1 must include a minimum observability baseline.

- structured JSON logs for backend and worker services
- correlation ID propagation across HTTP requests and async task executions
- metrics for queue depth, task completion, task failure, retry count, render duration, import duration, and publish success rate
- traceability from Project and TaskExecution to worker logs and audit events
- dashboard coverage for import, generation, render, and publish pipelines
- alert ownership defined for queue backlog, task stall, and elevated failure rates

## Frontend Acceptance Criteria

The Cinematic Ops Console direction must map to measurable delivery requirements.

Required Stage 1 screens:

- login and team selection
- workspace dashboard
- project detail workbench
- import flow
- transcript and tag analysis view
- generation console
- timeline editor
- render/export view
- publish console
- team, permissions, model center, and storage settings

Interaction requirements:

- user can create a project and reach import in no more than 3 primary clicks from workspace entry
- user can inspect current task progress without leaving the project workbench
- keyboard focus states must be visible on all interactive controls
- color contrast must meet accessible dark-theme readability standards
- primary generation and render actions must expose loading, progress, success, and failure states clearly

## External Dependency Strategy for Testing

Stage 1 test and local environments must not depend on live third-party services.

Requirements:

- adapter-based integrations for import providers, publish providers, storage providers, and AI model providers
- local mock or simulator implementations for supported platforms in CI
- deterministic fixtures for transcript, image, voice, and video generation outputs in automated tests
- contract tests for provider adapters without requiring production credentials
- Docker-based local environment that can run the full product with mocked external dependencies

## Domain Modeling Principles

1. **Separate external sources from internal assets**
   External platform imports first land in SourceImport / ImportedMedia and are then normalized into Asset records.

2. **Separate source content from generated content**
   Original media, transcript, and tags must remain distinct from generated scripts, images, voice, and rendered outputs.

3. **Separate jobs from outputs**
   GenerationJob tracks execution. Asset stores durable results.

4. **Treat team as permission boundary and project as creation boundary**
   Teams own governance. Projects own creation work.

5. **Separate editing state from rendered output**
   Timeline projects are not final videos. Rendered output must be separately modeled.

## Stage Alignment for Future Integrations

- **AIcut** maps primarily into TimelineProject, TimelineSnapshot, CompositionDraft, and RenderJob.
- **AiToEarn** maps primarily into GenerationJob, PromptTemplate, PublishJob, PublishRecord, TagSet, and KnowledgeCard.
- Existing current-repo import, clip, collection, and project capabilities should be incrementally re-homed into SourceImport, Asset, Project, and CompositionDraft-related flows.

## Core System Flows

### Flow A: Platform link to finished video
1. User enters a team workspace
2. User creates a project
3. User pastes a Douyin, Kuaishou, Bilibili, or YouTube link, or uses an authorized import method
4. The system fetches metadata, video, audio, and available subtitle/text material
5. The system triggers transcription and tag analysis
6. The user reviews summary, tags, and recommended highlights
7. The user triggers secondary generation:
   - copy
   - images
   - voice
   - video
8. The system creates a CompositionDraft
9. The user exports directly or opens the timeline editor for refinement
10. The user publishes to a target platform or exports locally

### Flow B: Local media to finished video
1. User uploads local media
2. The asset enters the same normalization and analysis flow
3. The rest of the pipeline remains identical to Flow A

### Flow C: Team collaboration
1. Team admin configures models, storage, and channels
2. Project members import, generate, edit, and publish based on permissions
3. Critical actions are logged
4. Admins can inspect tasks and failure reasons

## Processing Pipeline Design

### Import pipeline
After SourceImport creation, run background stages such as:

- fetch metadata
- fetch media
- normalize assets
- extract audio
- extract subtitles / transcript
- persist assets
- trigger analysis

Heavy operations must be asynchronous and retryable.

### Analysis pipeline
The analysis phase should output:

- Transcript
- TagSet
- KnowledgeCard
- script seeds
- cover-image keyword suggestions
- composition structure recommendations

### Generation pipeline
All generation actions should route through GenerationJob.

Typical input:
- transcript
- tags
- knowledge cards
- user style directives

Typical output:
- script assets
- image assets
- voice assets
- video assets
- composition drafts

This allows a unified job-status experience in the frontend.

### Editing pipeline
Once a CompositionDraft exists:

- user may export directly
- user may enter TimelineProject
- snapshots may be taken at major edits
- final output is produced through RenderJob

### Publishing pipeline
Publishing should depend on:

- rendered video asset
- caption asset
- tags
- selected publish channel
- publish parameters

Generation and publish concerns must stay separate.

## Error Handling Strategy

### Core principles

- synchronous APIs should accept work, not perform long-running heavy operations inline
- all heavy jobs must have status, progress, readable error state, and retry ability
- errors must be recorded in two forms:
  - user-readable explanation
  - diagnostic detail for engineers and operators

### Error categories

#### Import errors
- invalid link
- unsupported platform
- inaccessible content
- expired authorization
- media download failure

#### AI errors
- invalid model key
- timeout
- quota exhaustion
- malformed model output

#### Media-processing errors
- media parse failure
- FFmpeg failure
- timeline render failure
- storage write failure

#### Publish errors
- expired channel authorization
- invalid publish parameters
- upload failure
- platform rejection

### User-facing failure requirements

The workbench must always show:

- which step failed
- why it failed in user-readable language
- what the user can do next
- whether retry is available

The product must never collapse failures into a generic "task failed" state.

## Testing Strategy

The project must follow a full testing strategy from the beginning.

### Unit tests
Cover:
- permission evaluation
- platform link parsing
- tag extraction logic
- prompt-template variable handling
- task-state transitions
- storage adapters
- publish-parameter builders

### Integration tests
Cover:
- auth, teams, and permissions
- import API to task creation
- transcription persistence
- generation jobs to produced assets
- timeline draft save flows
- publish-job submission path

### End-to-end tests
Cover:
- create team and project
- import a public video
- review transcript and tags
- request copy / image / voice / video generation
- enter timeline editor
- export final output
- submit publish workflow

### Non-functional validation
Cover:
- large-file upload handling
- long-running task visibility
- permission overreach checks
- storage switch validation (local to MinIO/S3)
- model-switch behavior
- error recovery and retry behavior

## Phase Breakdown

### Sub-project A: Creator MVP

#### A1. Foundation
- unified FastAPI backend
- PostgreSQL
- Redis and worker layer
- local storage abstraction
- S3/MinIO-compatible adapter
- React workbench shell
- auth, teams, permissions, projects

#### A2. Ingestion and assetification
- four-platform ingestion
- upload ingestion
- asset persistence
- transcription
- tags / summary / knowledge cards

#### A3. Generation loop
- model center
- copy generation
- image generation
- voice generation
- video generation
- auto-composition

#### A4. Editing and publishing
- basic timeline editing
- render/export
- publish channels
- task-monitoring panel

### Sub-project B: AIcut + AiToEarn deep merge
- deeper AIcut project and editing integration
- snapshot / undo / enhanced editing tracks
- richer generation, style, and distribution workflows from AiToEarn
- stronger account and channel matrix support
- more advanced templates, personas, and reuse patterns

### Sub-project C: Platform Core
- tighter unified domain model
- centralized orchestration and eventing
- unified operations and observability
- advanced team collaboration capabilities
- stronger design-system and multi-workbench structure
- monetization capabilities such as quotas, plans, and billing hooks

## Final Recommendation

Proceed with:

- **delivery order:** A → B → C
- **architecture discipline:** platform-oriented boundaries from day one
- **backend direction:** FastAPI + PostgreSQL + Redis + local storage abstraction with S3/MinIO compatibility
- **frontend direction:** React workbench under the Cinematic Ops Console design system
- **core product principle:** unify import, understanding, generation, editing, and publishing under a single project-centered workflow rather than a loose set of utility pages
