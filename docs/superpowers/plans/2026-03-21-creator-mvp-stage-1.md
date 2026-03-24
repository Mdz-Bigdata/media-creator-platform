# Creator MVP Stage 1 Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the Stage 1 Creator MVP: a runnable end-to-end team workspace that supports four-platform import, transcript/tag extraction, AI generation, auto-composition, basic timeline editing, and publish workflows with a complete frontend and backend.

**Architecture:** Keep FastAPI as the single backend, standardize long-running work on Celery + Redis, and evolve the current repo toward a project-centered domain model without rewriting everything at once. Reuse the current project/processing/storage foundations where possible, introduce new Stage 1 modules behind clear service boundaries, and rebuild the frontend into a Cinematic Ops Console workspace on top of React + Vite.

**Tech Stack:** FastAPI, SQLAlchemy, PostgreSQL, Celery, Redis, local filesystem storage with S3/MinIO adapters, yt-dlp, FFmpeg, Pydantic v2, React, Vite, TypeScript, React Router, Ant Design, Zustand, Playwright, pytest

---

This plan covers **Sub-project A: Creator MVP** only.

The approved spec contains two additional later-phase subsystems:
- **Sub-project B:** AIcut + AiToEarn deep merge
- **Sub-project C:** Platform Core

Those should be written as separate follow-up plans after Stage 1 is implemented and validated. Do **not** try to implement B or C in this plan.

## Command Conventions

- Unless a step explicitly says otherwise, run commands from the repository root: `/Users/mindezhi/Luminary/media-creator-platform`
- Commands that start with `cd backend && ...` are executed from the repo root and then switch into `backend`
- Commands that start with `cd frontend && ...` are executed from the repo root and then switch into `frontend`
- All relative file paths in this plan are repo-root-relative

## File Structure Map

### Existing files to keep and evolve

- Modify: `backend/main.py` — application bootstrap, middleware, router registration, startup hooks
- Modify: `backend/api/v1/__init__.py` — unified v1 router composition
- Modify: `backend/core/unified_storage.py` — split into storage abstraction and adapters
- Modify: `frontend/src/App.tsx` — new route tree for workspace, project, settings, model center, publish
- Modify: `frontend/src/index.css` — global design tokens and base layout rules
- Modify: `frontend/src/pages/HomePage.tsx` — convert into workspace dashboard shell
- Modify: `frontend/src/pages/ProjectDetailPage.tsx` — convert into project workbench shell
- Modify: `frontend/src/services/api.ts` — shared API client with envelope handling and correlation IDs
- Modify: `docker-compose.yml` — Postgres, Redis, backend, frontend, worker, optional MinIO profile
- Modify: `backend/requirements.txt` — add missing runtime/test packages

### New backend directories and files

#### Core and infrastructure
- Create: `backend/core/config.py` — app settings, env parsing, feature toggles
- Create: `backend/core/database.py` — SQLAlchemy engine/session for PostgreSQL
- Create: `backend/core/api_contract.py` — success/error response envelope helpers
- Create: `backend/core/correlation.py` — correlation ID middleware and helpers
- Create: `backend/core/security.py` — auth/password/token helpers
- Create: `backend/core/idempotency.py` — idempotency key validation and persistence helpers
- Create: `backend/core/task_execution.py` — canonical TaskExecution status helpers/state transitions
- Create: `backend/core/storage/base.py` — storage protocol
- Create: `backend/core/storage/local.py` — local storage adapter
- Create: `backend/core/storage/s3.py` — S3/MinIO-compatible adapter
- Create: `backend/core/storage/factory.py` — storage adapter selection by team config

#### Domain models
- Create: `backend/models/base.py`
- Create: `backend/models/user.py`
- Create: `backend/models/team.py`
- Create: `backend/models/team_membership.py`
- Create: `backend/models/permission_grant.py`
- Create: `backend/models/project_v2.py`
- Create: `backend/models/project_member.py`
- Create: `backend/models/source_connection.py`
- Create: `backend/models/credential_consent.py`
- Create: `backend/models/credential_scope_grant.py`
- Create: `backend/models/source_import.py`
- Create: `backend/models/imported_media.py`
- Create: `backend/models/asset.py`
- Create: `backend/models/transcript.py`
- Create: `backend/models/tag_set.py`
- Create: `backend/models/knowledge_card.py`
- Create: `backend/models/model_provider.py`
- Create: `backend/models/team_model_config.py`
- Create: `backend/models/generation_job.py`
- Create: `backend/models/prompt_template.py`
- Create: `backend/models/composition_draft.py`
- Create: `backend/models/timeline_project.py`
- Create: `backend/models/timeline_snapshot.py`
- Create: `backend/models/render_job.py`
- Create: `backend/models/publish_channel.py`
- Create: `backend/models/publish_job.py`
- Create: `backend/models/publish_record.py`
- Create: `backend/models/storage_config.py`
- Create: `backend/models/task_execution_v2.py`
- Create: `backend/models/audit_log.py`
- Create: `backend/models/idempotency_record.py`
- Modify: `backend/models/__init__.py` — export Stage 1 models

#### Schemas
- Create: `backend/schemas/common.py`
- Create: `backend/schemas/auth.py`
- Create: `backend/schemas/team.py`
- Create: `backend/schemas/project_v2.py`
- Create: `backend/schemas/source_import.py`
- Create: `backend/schemas/analysis.py`
- Create: `backend/schemas/generation.py`
- Create: `backend/schemas/composition.py`
- Create: `backend/schemas/timeline.py`
- Create: `backend/schemas/publish.py`
- Create: `backend/schemas/model_center.py`
- Create: `backend/schemas/task_execution.py`
- Create: `backend/schemas/storage.py`

#### Services
- Create: `backend/services/auth_service.py`
- Create: `backend/services/team_service.py`
- Create: `backend/services/permission_service.py`
- Create: `backend/services/project_service_v2.py`
- Create: `backend/services/compliance_service.py`
- Create: `backend/services/source_import_service.py`
- Create: `backend/services/source_provider/base.py`
- Create: `backend/services/source_provider/public_link_provider.py`
- Create: `backend/services/source_provider/credential_provider.py`
- Create: `backend/services/source_provider/provider_factory.py`
- Create: `backend/services/source_provider/youtube_provider.py`
- Create: `backend/services/source_provider/bilibili_provider.py`
- Create: `backend/services/source_provider/douyin_provider.py`
- Create: `backend/services/source_provider/kuaishou_provider.py`
- Create: `backend/services/analysis_service.py`
- Create: `backend/services/tag_service.py`
- Create: `backend/services/knowledge_card_service.py`
- Create: `backend/services/model_center_service.py`
- Create: `backend/services/generation_service.py`
- Create: `backend/services/composition_service.py`
- Create: `backend/services/timeline_service.py`
- Create: `backend/services/publish_service.py`
- Create: `backend/services/task_execution_service.py`
- Create: `backend/services/audit_service.py`
- Create: `backend/services/secrets_service.py`
- Create: `backend/services/storage_config_service.py`

#### API routers
- Create: `backend/api/v1/auth.py`
- Create: `backend/api/v1/teams.py`
- Create: `backend/api/v1/projects_v2.py`
- Create: `backend/api/v1/imports.py`
- Create: `backend/api/v1/analysis.py`
- Create: `backend/api/v1/generation.py`
- Create: `backend/api/v1/compositions.py`
- Create: `backend/api/v1/timeline_v2.py`
- Create: `backend/api/v1/publish_v2.py`
- Create: `backend/api/v1/model_center.py`
- Create: `backend/api/v1/storage_configs.py`
- Create: `backend/api/v1/task_execution.py`

#### Celery tasks
- Create: `backend/tasks/task_execution_tasks.py`
- Create: `backend/tasks/import_tasks.py`
- Create: `backend/tasks/analysis_tasks.py`
- Create: `backend/tasks/generation_tasks.py`
- Create: `backend/tasks/composition_tasks.py`
- Create: `backend/tasks/render_tasks.py`
- Create: `backend/tasks/publish_tasks.py`
- Modify: `backend/tasks/__init__.py`

#### Tests
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/unit/test_api_contract.py`
- Create: `backend/tests/unit/test_permission_service.py`
- Create: `backend/tests/unit/test_compliance_service.py`
- Create: `backend/tests/unit/test_task_execution_state_machine.py`
- Create: `backend/tests/unit/test_storage_factory.py`
- Create: `backend/tests/unit/test_idempotency.py`
- Create: `backend/tests/integration/test_auth_teams_projects.py`
- Create: `backend/tests/integration/test_import_submission.py`
- Create: `backend/tests/integration/test_generation_submission.py`
- Create: `backend/tests/integration/test_publish_submission.py`

### New frontend directories and files

#### App shell and routes
- Create: `frontend/src/layouts/WorkspaceLayout.tsx`
- Create: `frontend/src/routes/AppRoutes.tsx`
- Modify: `frontend/src/App.tsx`

#### Design system and tokens
- Create: `frontend/src/styles/tokens.css`
- Create: `frontend/src/styles/workbench.css`
- Create: `frontend/src/styles/panels.css`
- Modify: `frontend/src/index.css`

#### State and API
- Create: `frontend/src/types/api.ts`
- Create: `frontend/src/types/domain.ts`
- Create: `frontend/src/store/useAuthStore.ts`
- Create: `frontend/src/store/useWorkspaceStore.ts`
- Create: `frontend/src/store/useTaskExecutionStore.ts`
- Modify: `frontend/src/store/useProjectStore.ts`
- Create: `frontend/src/services/httpClient.ts`
- Modify: `frontend/src/services/api.ts`
- Create: `frontend/src/services/authApi.ts`
- Create: `frontend/src/services/teamApi.ts`
- Create: `frontend/src/services/importApi.ts`
- Create: `frontend/src/services/generationApi.ts`
- Create: `frontend/src/services/publishApi.ts`
- Create: `frontend/src/services/modelCenterApi.ts`

#### Pages
- Create: `frontend/src/pages/LoginPage.tsx`
- Create: `frontend/src/pages/WorkspacePage.tsx`
- Create: `frontend/src/pages/ProjectWorkbenchPage.tsx`
- Create: `frontend/src/pages/ImportStudioPage.tsx`
- Create: `frontend/src/pages/ModelCenterPage.tsx`
- Create: `frontend/src/pages/PublishPage.tsx`
- Create: `frontend/src/pages/TeamSettingsPage.tsx`
- Modify: `frontend/src/pages/HomePage.tsx`
- Modify: `frontend/src/pages/ProjectDetailPage.tsx`
- Modify: `frontend/src/pages/SettingsPage.tsx`

#### Components
- Create: `frontend/src/components/workbench/WorkbenchHero.tsx`
- Create: `frontend/src/components/workbench/ProjectRail.tsx`
- Create: `frontend/src/components/workbench/TaskPulsePanel.tsx`
- Create: `frontend/src/components/imports/ImportSourceCard.tsx`
- Create: `frontend/src/components/imports/ImportRequestForm.tsx`
- Create: `frontend/src/components/imports/ImportHistoryPanel.tsx`
- Create: `frontend/src/components/analysis/TranscriptPanel.tsx`
- Create: `frontend/src/components/analysis/TagClusterPanel.tsx`
- Create: `frontend/src/components/generation/GenerationFlowPanel.tsx`
- Create: `frontend/src/components/generation/GenerationJobCard.tsx`
- Create: `frontend/src/components/composition/CompositionDraftPanel.tsx`
- Create: `frontend/src/components/timeline/TimelineWorkbench.tsx`
- Create: `frontend/src/components/publish/PublishComposer.tsx`
- Create: `frontend/src/components/settings/ModelConfigPanel.tsx`
- Create: `frontend/src/components/settings/StorageConfigPanel.tsx`

#### Frontend tests
- Create: `frontend/src/test/setup.ts`
- Create: `frontend/src/components/imports/ImportRequestForm.test.tsx`
- Create: `frontend/src/components/generation/GenerationFlowPanel.test.tsx`
- Create: `frontend/src/pages/WorkspacePage.test.tsx`
- Create: `frontend/e2e/workspace-mvp.spec.ts`
- Create: `frontend/e2e/mocks/import-provider.json`
- Create: `frontend/e2e/mocks/generation-result.json`
- Create: `frontend/e2e/mocks/publish-result.json`

## Chunk 1: Foundation and Architecture Baseline

### Task 1: Establish backend and frontend test/runtime baseline

**Files:**
- Modify: `backend/requirements.txt`
- Modify: `frontend/package.json`
- Create: `frontend/vitest.config.ts`
- Create: `frontend/src/test/setup.ts`
- Create: `backend/core/config.py`
- Create: `backend/core/database.py`
- Create: `backend/tests/unit/test_config.py`

- [ ] **Step 1: Write the failing test**

```python
from core.config import Settings


def test_settings_build_postgres_url_from_env():
    settings = Settings(
        APP_ENV="test",
        POSTGRES_HOST="localhost",
        POSTGRES_PORT=5432,
        POSTGRES_DB="media_creator",
        POSTGRES_USER="postgres",
        POSTGRES_PASSWORD="postgres",
    )

    assert settings.database_url == "postgresql+psycopg://postgres:postgres@localhost:5432/media_creator"
```

```ts
import { defineConfig } from 'vitest/config'

export default defineConfig({
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.ts'],
  },
})
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/unit/test_config.py -v`
Expected: FAIL with `ModuleNotFoundError` or missing `Settings`; and `cd frontend && npm test -- --run` should fail because Vitest tooling is not configured yet

- [ ] **Step 3: Write minimal implementation**

```python
# backend/core/config.py
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_ENV: str = "development"
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "media_creator"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )
```

```json
// frontend/package.json scripts snippet
{
  "scripts": {
    "test": "vitest"
  }
}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/unit/test_config.py -v && cd ../frontend && npm test -- --run`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/requirements.txt backend/core/config.py backend/core/database.py backend/tests/unit/test_config.py frontend/package.json frontend/vitest.config.ts frontend/src/test/setup.ts
git commit -m "feat: add runtime and frontend test baseline"
```

### Task 2: Standardize API response envelope and correlation IDs

**Files:**
- Create: `backend/core/api_contract.py`
- Create: `backend/core/correlation.py`
- Modify: `backend/main.py`
- Test: `backend/tests/unit/test_api_contract.py`

- [ ] **Step 1: Write the failing test**

```python
from core.api_contract import success_response, error_response


def test_success_response_uses_required_envelope():
    payload = success_response(data={"id": "p1"}, correlation_id="corr-1")

    assert payload == {
        "success": True,
        "data": {"id": "p1"},
        "error": None,
        "meta": {"correlation_id": "corr-1"},
    }
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/unit/test_api_contract.py::test_success_response_uses_required_envelope -v`
Expected: FAIL with missing helper

- [ ] **Step 3: Write minimal implementation**

```python
# backend/core/api_contract.py
def success_response(data, correlation_id, meta=None):
    response_meta = {"correlation_id": correlation_id}
    if meta:
        response_meta.update(meta)
    return {"success": True, "data": data, "error": None, "meta": response_meta}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/unit/test_api_contract.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/core/api_contract.py backend/core/correlation.py backend/main.py backend/tests/unit/test_api_contract.py
git commit -m "feat: standardize api envelopes and correlation ids"
```

### Task 3: Enable backend test tooling and local services

**Files:**
- Modify: `backend/requirements.txt`
- Modify: `docker-compose.yml`
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/unit/test_database_config.py`

- [ ] **Step 1: Write the failing test**

```python
from core.config import Settings


def test_test_session_bootstraps_db_url(test_settings: Settings):
    assert test_settings.database_url.startswith("postgresql+psycopg://")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/unit/test_database_config.py -v`
Expected: FAIL because fixtures or packages are missing

- [ ] **Step 3: Write minimal implementation**

```python
# backend/tests/conftest.py
import pytest
from core.config import Settings


@pytest.fixture
def test_settings():
    return Settings(
        POSTGRES_HOST="localhost",
        POSTGRES_PORT=5432,
        POSTGRES_DB="media_creator_test",
        POSTGRES_USER="postgres",
        POSTGRES_PASSWORD="postgres",
    )
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/unit/test_database_config.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/requirements.txt backend/tests/conftest.py backend/tests/unit/test_database_config.py docker-compose.yml
git commit -m "test: add backend test harness and local service baseline"
```

## Chunk 2: Auth, Teams, Permissions, and Stage 1 Core Domain

### Task 4: Add user/team/auth models and migrations baseline

**Files:**
- Create: `backend/models/base.py`
- Create: `backend/models/user.py`
- Create: `backend/models/team.py`
- Create: `backend/models/team_membership.py`
- Create: `backend/models/permission_grant.py`
- Modify: `backend/models/__init__.py`
- Test: `backend/tests/integration/test_auth_teams_projects.py`

- [ ] **Step 1: Write the failing test**

```python
def test_team_owner_membership_is_persisted(db_session):
    user = User(email="owner@example.com", password_hash="hash")
    team = Team(name="Core Team", slug="core-team", owner_user=user)
    membership = TeamMembership(team=team, user=user, role="owner", status="active")

    db_session.add_all([user, team, membership])
    db_session.commit()

    assert membership.team_id == team.id
    assert membership.user_id == user.id
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/integration/test_auth_teams_projects.py::test_team_owner_membership_is_persisted -v`
Expected: FAIL with missing models

- [ ] **Step 3: Write minimal implementation**

```python
# backend/models/team_membership.py
class TeamMembership(Base):
    __tablename__ = "team_memberships"
    id = mapped_column(UUID, primary_key=True, default=uuid4)
    team_id = mapped_column(ForeignKey("teams.id"), nullable=False)
    user_id = mapped_column(ForeignKey("users.id"), nullable=False)
    role = mapped_column(String(32), nullable=False)
    status = mapped_column(String(32), default="active", nullable=False)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/integration/test_auth_teams_projects.py -v`
Expected: PASS for the new persistence test

- [ ] **Step 5: Commit**

```bash
git add backend/models/base.py backend/models/user.py backend/models/team.py backend/models/team_membership.py backend/models/permission_grant.py backend/models/__init__.py backend/tests/integration/test_auth_teams_projects.py
git commit -m "feat: add auth and team domain models"
```

### Task 5: Implement auth and team APIs

**Files:**
- Create: `backend/schemas/auth.py`
- Create: `backend/schemas/team.py`
- Create: `backend/services/auth_service.py`
- Create: `backend/services/team_service.py`
- Create: `backend/api/v1/auth.py`
- Create: `backend/api/v1/teams.py`
- Modify: `backend/api/v1/__init__.py`
- Test: `backend/tests/integration/test_auth_teams_projects.py`

- [ ] **Step 1: Write the failing test**

```python
def test_register_creates_user_and_default_team(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "owner@example.com", "password": "StrongPass123!", "team_name": "Studio Alpha"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["team"]["name"] == "Studio Alpha"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/integration/test_auth_teams_projects.py::test_register_creates_user_and_default_team -v`
Expected: FAIL with 404 or missing route

- [ ] **Step 3: Write minimal implementation**

```python
# backend/api/v1/auth.py
@router.post("/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    result = service.register(payload)
    return success_response(data=result, correlation_id=get_correlation_id())
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/integration/test_auth_teams_projects.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/schemas/auth.py backend/schemas/team.py backend/services/auth_service.py backend/services/team_service.py backend/api/v1/auth.py backend/api/v1/teams.py backend/api/v1/__init__.py backend/tests/integration/test_auth_teams_projects.py
git commit -m "feat: add auth and team management apis"
```

### Task 6: Implement permission evaluation and project creation baseline

**Files:**
- Create: `backend/services/permission_service.py`
- Create: `backend/schemas/project_v2.py`
- Create: `backend/models/project_v2.py`
- Create: `backend/models/project_member.py`
- Create: `backend/services/project_service_v2.py`
- Create: `backend/api/v1/projects_v2.py`
- Test: `backend/tests/unit/test_permission_service.py`
- Test: `backend/tests/integration/test_auth_teams_projects.py`

- [ ] **Step 1: Write the failing test**

```python
def test_explicit_deny_wins_over_role_allow(permission_service, active_user, active_team):
    permission_service.grant_role_permission(active_team.id, "member", "project.create", "allow")
    permission_service.grant_user_permission(active_team.id, active_user.id, "project.create", "deny")

    allowed = permission_service.has_permission(active_user.id, active_team.id, "project.create")

    assert allowed is False
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/unit/test_permission_service.py -v`
Expected: FAIL with missing service

- [ ] **Step 3: Write minimal implementation**

```python
# backend/services/permission_service.py
class PermissionService:
    def has_permission(self, user_id: str, team_id: str, permission_key: str) -> bool:
        if self._has_explicit_deny(user_id, team_id, permission_key):
            return False
        if self._has_explicit_allow(user_id, team_id, permission_key):
            return True
        return self._role_allows(user_id, team_id, permission_key)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/unit/test_permission_service.py tests/integration/test_auth_teams_projects.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/services/permission_service.py backend/schemas/project_v2.py backend/models/project_v2.py backend/models/project_member.py backend/services/project_service_v2.py backend/api/v1/projects_v2.py backend/tests/unit/test_permission_service.py backend/tests/integration/test_auth_teams_projects.py
git commit -m "feat: add permission evaluation and project apis"
```

## Chunk 3: Imports, Compliance, Storage, and Task Execution

### Task 7: Add canonical TaskExecution and business-job state machine helpers

**Files:**
- Create: `backend/models/task_execution_v2.py`
- Create: `backend/schemas/task_execution.py`
- Create: `backend/core/task_execution.py`
- Create: `backend/services/task_execution_service.py`
- Test: `backend/tests/unit/test_task_execution_state_machine.py`
- Test: `backend/tests/unit/test_business_job_state_machines.py`

- [ ] **Step 1: Write the failing test**

```python
from core.task_execution import can_transition, can_transition_job


def test_task_execution_rejects_invalid_transition():
    assert can_transition("queued", "running") is True
    assert can_transition("succeeded", "running") is False


def test_publish_job_rejects_invalid_state_transition():
    assert can_transition_job("publish", "queued", "validating") is True
    assert can_transition_job("publish", "completed", "uploading") is False
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/unit/test_task_execution_state_machine.py -v`
Expected: FAIL because helper does not exist

- [ ] **Step 3: Write minimal implementation**

```python
# backend/core/task_execution.py
_ALLOWED = {
    "queued": {"running"},
    "running": {"succeeded", "failed_retryable", "failed_terminal", "cancelled", "timed_out"},
    "failed_retryable": {"queued"},
}

_JOB_ALLOWED = {
    "source_import": {"draft": {"queued"}, "queued": {"fetching_metadata"}},
    "generation": {"draft": {"queued"}, "queued": {"running"}},
    "render": {"queued": {"preparing"}, "preparing": {"rendering"}},
    "publish": {"queued": {"validating"}, "validating": {"uploading", "failed_terminal"}},
}


def can_transition(current: str, target: str) -> bool:
    return target in _ALLOWED.get(current, set())


def can_transition_job(job_type: str, current: str, target: str) -> bool:
    return target in _JOB_ALLOWED.get(job_type, {}).get(current, set())
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/unit/test_task_execution_state_machine.py tests/unit/test_business_job_state_machines.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/models/task_execution_v2.py backend/schemas/task_execution.py backend/core/task_execution.py backend/services/task_execution_service.py backend/tests/unit/test_task_execution_state_machine.py backend/tests/unit/test_business_job_state_machines.py
git commit -m "feat: add task and business job state machines"
```

### Task 8: Add storage abstraction for local and S3/MinIO

**Files:**
- Create: `backend/core/storage/base.py`
- Create: `backend/core/storage/local.py`
- Create: `backend/core/storage/s3.py`
- Create: `backend/core/storage/factory.py`
- Modify: `backend/core/unified_storage.py`
- Create: `backend/models/storage_config.py`
- Create: `backend/services/storage_config_service.py`
- Test: `backend/tests/unit/test_storage_factory.py`

- [ ] **Step 1: Write the failing test**

```python
from core.storage.factory import build_storage_adapter


def test_storage_factory_builds_local_adapter_by_default():
    adapter = build_storage_adapter({"driver": "local"})
    assert adapter.driver_name == "local"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/unit/test_storage_factory.py -v`
Expected: FAIL because factory does not exist

- [ ] **Step 3: Write minimal implementation**

```python
# backend/core/storage/factory.py
from core.storage.local import LocalStorageAdapter
from core.storage.s3 import S3StorageAdapter


def build_storage_adapter(config: dict):
    if config.get("driver") in {"s3", "minio"}:
        return S3StorageAdapter(config)
    return LocalStorageAdapter(config)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/unit/test_storage_factory.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/core/storage/base.py backend/core/storage/local.py backend/core/storage/s3.py backend/core/storage/factory.py backend/core/unified_storage.py backend/models/storage_config.py backend/services/storage_config_service.py backend/tests/unit/test_storage_factory.py
git commit -m "feat: add pluggable storage adapters"
```

### Task 9: Implement compliance preflight and credential consent models

**Files:**
- Create: `backend/models/source_connection.py`
- Create: `backend/models/credential_consent.py`
- Create: `backend/models/credential_scope_grant.py`
- Create: `backend/models/source_import.py`
- Create: `backend/models/imported_media.py`
- Create: `backend/services/compliance_service.py`
- Create: `backend/schemas/source_import.py`
- Test: `backend/tests/unit/test_compliance_service.py`
- Test: `backend/tests/integration/test_platform_provider_contracts.py`

- [ ] **Step 1: Write the failing test**

```python
def test_preflight_rejects_cookie_import_without_consent(compliance_service):
    result = compliance_service.validate_import(
        team_id="team-1",
        user_id="user-1",
        platform="douyin",
        auth_mode="cookie",
        permission_keys=["asset.import"],
        has_consent=False,
    )

    assert result.allowed is False
    assert result.error_code == "missing_consent"


def test_preflight_rejects_publish_when_team_scope_is_invalid(compliance_service):
    result = compliance_service.validate_publish(
        team_id="team-1",
        user_id="user-1",
        platform="youtube",
        auth_mode="oauth",
        has_permission=True,
        has_consent=True,
        has_team_scope=False,
        payload_valid=True,
    )

    assert result.allowed is False
    assert result.error_code == "invalid_team_scope"


def test_credential_backed_publish_emits_immutable_audit_event(publish_service, audit_service):
    publish_service.record_credential_publish_event(team_id="team-1", actor_user_id="user-1")

    assert audit_service.last_event.action == "publish.credential_used"
    assert audit_service.last_event.is_immutable is True
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/unit/test_compliance_service.py -v`
Expected: FAIL because service is missing

- [ ] **Step 3: Write minimal implementation**

```python
# backend/services/compliance_service.py
ALLOWED_AUTH_MODES = {
    "douyin": {"public_link", "cookie", "account_token"},
    "kuaishou": {"public_link", "cookie", "account_token"},
    "bilibili": {"public_link", "cookie", "oauth", "account_token"},
    "youtube": {"public_link", "oauth", "account_token"},
}
```

```python
# backend/tests/integration/test_platform_provider_contracts.py
@pytest.mark.parametrize("platform", ["youtube", "bilibili", "douyin", "kuaishou"])
def test_public_link_provider_contract(platform: str, provider_factory):
    provider = provider_factory.build(platform=platform, auth_mode="public_link")
    result = provider.validate_source_url("https://example.com/watch?v=demo")
    assert result.platform == platform
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/unit/test_compliance_service.py tests/integration/test_platform_provider_contracts.py -v`
Expected: PASS, including team scope, consent, permission, policy, and immutable audit enforcement for credential-backed actions

- [ ] **Step 5: Commit**

```bash
git add backend/models/source_connection.py backend/models/credential_consent.py backend/models/credential_scope_grant.py backend/models/source_import.py backend/models/imported_media.py backend/services/compliance_service.py backend/services/source_provider/base.py backend/services/source_provider/public_link_provider.py backend/services/source_provider/credential_provider.py backend/services/source_provider/provider_factory.py backend/services/source_provider/youtube_provider.py backend/services/source_provider/bilibili_provider.py backend/services/source_provider/douyin_provider.py backend/services/source_provider/kuaishou_provider.py backend/schemas/source_import.py backend/tests/unit/test_compliance_service.py backend/tests/integration/test_platform_provider_contracts.py
git commit -m "feat: add import compliance and platform provider contracts"
```

### Task 10: Add full idempotent import submission API and Celery handoff

**Files:**
- Create: `backend/core/idempotency.py`
- Create: `backend/services/source_import_service.py`
- Create: `backend/api/v1/imports.py`
- Create: `backend/tasks/import_tasks.py`
- Create: `backend/tasks/maintenance.py`
- Modify: `backend/api/v1/__init__.py`
- Test: `backend/tests/unit/test_idempotency.py`
- Test: `backend/tests/integration/test_import_submission.py`

- [ ] **Step 1: Write the failing test**

```python
def test_duplicate_import_request_returns_original_task(client, auth_headers):
    payload = {
        "project_id": "project-1",
        "platform": "youtube",
        "source_url": "https://youtube.com/watch?v=abc123",
        "auth_mode": "public_link",
    }

    first = client.post("/api/v1/imports", json=payload, headers={**auth_headers, "Idempotency-Key": "import-1"})
    second = client.post("/api/v1/imports", json=payload, headers={**auth_headers, "Idempotency-Key": "import-1"})

    assert first.status_code == 200
    assert second.json()["data"]["task_execution_id"] == first.json()["data"]["task_execution_id"]


def test_same_idempotency_key_with_different_payload_returns_conflict(client, auth_headers):
    first = {
        "project_id": "project-1",
        "platform": "youtube",
        "source_url": "https://youtube.com/watch?v=abc123",
        "auth_mode": "public_link",
    }
    second = {
        "project_id": "project-1",
        "platform": "youtube",
        "source_url": "https://youtube.com/watch?v=xyz999",
        "auth_mode": "public_link",
    }

    client.post("/api/v1/imports", json=first, headers={**auth_headers, "Idempotency-Key": "import-1"})
    conflict = client.post("/api/v1/imports", json=second, headers={**auth_headers, "Idempotency-Key": "import-1"})

    assert conflict.status_code == 409
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/unit/test_idempotency.py tests/integration/test_import_submission.py -v`
Expected: FAIL with missing route/helper

- [ ] **Step 3: Write minimal implementation**

```python
# backend/api/v1/imports.py
@router.post("")
def submit_import(payload: SourceImportCreate, request: Request, db: Session = Depends(get_db)):
    key = request.headers["Idempotency-Key"]
    result = SourceImportService(db).submit(payload, idempotency_key=key)
    return success_response(data=result, correlation_id=get_correlation_id())
```

```python
# backend/core/idempotency.py
# dedup scope: team_id + route + idempotency_key
# persist normalized request fingerprint and created record refs for >= 24h
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/unit/test_idempotency.py tests/integration/test_import_submission.py -v`
Expected: PASS, including duplicate replay success, same-key different-payload 409 conflict handling, 24h retention semantics, and scheduled cleanup behavior

- [ ] **Step 5: Commit**

```bash
git add backend/core/idempotency.py backend/models/idempotency_record.py backend/services/source_import_service.py backend/api/v1/imports.py backend/tasks/import_tasks.py backend/tasks/maintenance.py backend/api/v1/__init__.py backend/tests/unit/test_idempotency.py backend/tests/integration/test_import_submission.py
git commit -m "feat: add full idempotent import submission workflow"
```

## Chunk 4: Analysis, Model Center, Generation, and Composition

### Task 11: Implement transcript/tag/knowledge-card persistence flow

**Files:**
- Create: `backend/models/asset.py`
- Create: `backend/models/transcript.py`
- Create: `backend/models/tag_set.py`
- Create: `backend/models/knowledge_card.py`
- Create: `backend/services/analysis_service.py`
- Create: `backend/services/tag_service.py`
- Create: `backend/services/knowledge_card_service.py`
- Create: `backend/api/v1/analysis.py`
- Create: `backend/tasks/analysis_tasks.py`
- Test: `backend/tests/integration/test_import_submission.py`

- [ ] **Step 1: Write the failing test**

```python
def test_analysis_task_creates_transcript_and_tagset(db_session, imported_video_asset):
    result = AnalysisService(db_session).create_analysis_records(
        project_id=imported_video_asset.project_id,
        source_asset_id=imported_video_asset.id,
        transcript_text="hello world",
        tags=["科技", "教程"],
    )

    assert result.transcript.full_text == "hello world"
    assert result.tag_set.tags_json == ["科技", "教程"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/integration/test_import_submission.py::test_analysis_task_creates_transcript_and_tagset -v`
Expected: FAIL because service/models are missing

- [ ] **Step 3: Write minimal implementation**

```python
# backend/services/analysis_service.py
class AnalysisService:
    def create_analysis_records(self, project_id, source_asset_id, transcript_text, tags):
        transcript = Transcript(asset_id=source_asset_id, full_text=transcript_text, language="zh")
        tag_set = TagSet(project_id=project_id, source_asset_id=source_asset_id, tags_json=tags, topics_json=[], keywords_json=[], summary="")
        self.db.add_all([transcript, tag_set])
        self.db.commit()
        return SimpleNamespace(transcript=transcript, tag_set=tag_set)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/integration/test_import_submission.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/models/asset.py backend/models/transcript.py backend/models/tag_set.py backend/models/knowledge_card.py backend/services/analysis_service.py backend/services/tag_service.py backend/services/knowledge_card_service.py backend/api/v1/analysis.py backend/tasks/analysis_tasks.py backend/tests/integration/test_import_submission.py
git commit -m "feat: add analysis persistence workflow"
```

### Task 12: Add model center domain, full secrets lifecycle handling, and APIs

**Files:**
- Create: `backend/models/model_provider.py`
- Create: `backend/models/team_model_config.py`
- Create: `backend/models/prompt_template.py`
- Create: `backend/schemas/model_center.py`
- Create: `backend/services/model_center_service.py`
- Create: `backend/services/secrets_service.py`
- Create: `backend/utils/crypto.py`
- Create: `backend/api/v1/model_center.py`
- Test: `backend/tests/integration/test_generation_submission.py`
- Test: `backend/tests/unit/test_secrets_service.py`

- [ ] **Step 1: Write the failing test**

```python
def test_team_can_create_default_text_model_config(client, auth_headers):
    response = client.post(
        "/api/v1/model-center/configs",
        json={
            "provider_key": "qwen",
            "model_name": "qwen-plus",
            "capabilities": ["copy", "tags"],
            "api_key": "secret-key",
            "is_default": True,
        },
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["data"]["model_name"] == "qwen-plus"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/integration/test_generation_submission.py::test_team_can_create_default_text_model_config -v`
Expected: FAIL with missing route

- [ ] **Step 3: Write minimal implementation**

```python
# backend/services/model_center_service.py
class ModelCenterService:
    def create_team_model_config(self, team_id: str, payload: TeamModelConfigCreate):
        secret_ref = self.secrets_service.store_team_secret(team_id=team_id, value=payload.api_key)
        config = TeamModelConfig(team_id=team_id, provider_key=payload.provider_key, model_name=payload.model_name, api_key_ref=secret_ref, is_default=payload.is_default)
        self.db.add(config)
        self.db.commit()
        return config
```

```python
# backend/tests/unit/test_secrets_service.py
def test_secret_service_never_returns_raw_secret(secrets_service):
    secret_ref = secrets_service.store_team_secret(team_id="team-1", value="secret-key")

    secret_record = secrets_service.get_secret_metadata(secret_ref)

    assert secret_record.ref == secret_ref
    assert not hasattr(secret_record, "value")


def test_secret_service_rotates_secret_and_emits_audit_event(secrets_service, audit_service):
    secret_ref = secrets_service.store_team_secret(team_id="team-1", value="secret-key")

    rotated_ref = secrets_service.rotate_team_secret(secret_ref=secret_ref, new_value="secret-key-2")

    assert rotated_ref != secret_ref
    assert audit_service.last_event.action == "secret.rotate"


def test_break_glass_secret_access_is_audited(secrets_service, audit_service):
    secret_ref = secrets_service.store_team_secret(team_id="team-1", value="secret-key")

    secrets_service.break_glass_access(secret_ref=secret_ref, actor_user_id="admin-1", reason="incident")

    assert audit_service.last_event.action == "secret.break_glass"


def test_secret_ciphertext_is_encrypted_at_rest(secrets_service, raw_secret_repository):
    secret_ref = secrets_service.store_team_secret(team_id="team-1", value="secret-key")

    row = raw_secret_repository.get(secret_ref)

    assert row.ciphertext != "secret-key"
    assert row.ciphertext.startswith("enc:")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/integration/test_generation_submission.py::test_team_can_create_default_text_model_config tests/unit/test_secrets_service.py -v`
Expected: PASS, including encrypted-at-rest storage, rotation, and break-glass audit coverage

- [ ] **Step 5: Commit**

```bash
git add backend/models/model_provider.py backend/models/team_model_config.py backend/models/prompt_template.py backend/schemas/model_center.py backend/services/model_center_service.py backend/services/secrets_service.py backend/utils/crypto.py backend/api/v1/model_center.py backend/tests/integration/test_generation_submission.py backend/tests/unit/test_secrets_service.py
git commit -m "feat: add encrypted secrets-backed model center apis"
```

### Task 13: Implement generation job submission and composition draft creation

**Files:**
- Create: `backend/models/generation_job.py`
- Create: `backend/models/composition_draft.py`
- Create: `backend/schemas/generation.py`
- Create: `backend/schemas/composition.py`
- Create: `backend/services/generation_service.py`
- Create: `backend/services/composition_service.py`
- Create: `backend/api/v1/generation.py`
- Create: `backend/api/v1/compositions.py`
- Create: `backend/tasks/generation_tasks.py`
- Create: `backend/tasks/composition_tasks.py`
- Test: `backend/tests/integration/test_generation_submission.py`

- [ ] **Step 1: Write the failing test**

```python
def test_generate_copy_job_returns_task_and_job(client, auth_headers, project_with_analysis):
    response = client.post(
        "/api/v1/generation/jobs",
        json={"project_id": project_with_analysis.id, "job_type": "copy", "tag_set_id": project_with_analysis.tag_set_id},
        headers={**auth_headers, "Idempotency-Key": "gen-copy-1"},
    )

    assert response.status_code == 200
    assert response.json()["data"]["job_type"] == "copy"
    assert response.json()["data"]["task_execution_id"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/integration/test_generation_submission.py -v`
Expected: FAIL with missing route or models

- [ ] **Step 3: Write minimal implementation**

```python
# backend/services/generation_service.py
class GenerationService:
    def submit_job(self, payload, idempotency_key: str):
        job = GenerationJob(project_id=payload.project_id, job_type=payload.job_type, status="queued")
        task = self.task_execution_service.create(task_type=f"generation:{payload.job_type}", project_id=payload.project_id, idempotency_key=idempotency_key)
        job.task_execution_id = task.id
        self.db.add(job)
        self.db.commit()
        return {"id": str(job.id), "job_type": job.job_type, "task_execution_id": str(task.id)}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/integration/test_generation_submission.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/models/generation_job.py backend/models/composition_draft.py backend/schemas/generation.py backend/schemas/composition.py backend/services/generation_service.py backend/services/composition_service.py backend/api/v1/generation.py backend/api/v1/compositions.py backend/tasks/generation_tasks.py backend/tasks/composition_tasks.py backend/tests/integration/test_generation_submission.py
git commit -m "feat: add generation and composition draft workflows"
```

## Chunk 5: Timeline, Render, Publish, and Frontend Workbench

### Task 14: Add timeline, render, publish, and publish-preflight backend flows

**Files:**
- Create: `backend/models/timeline_project.py`
- Create: `backend/models/timeline_snapshot.py`
- Create: `backend/models/render_job.py`
- Create: `backend/models/publish_channel.py`
- Create: `backend/models/publish_job.py`
- Create: `backend/models/publish_record.py`
- Create: `backend/schemas/timeline.py`
- Create: `backend/schemas/publish.py`
- Create: `backend/services/timeline_service.py`
- Create: `backend/services/publish_service.py`
- Create: `backend/api/v1/timeline_v2.py`
- Create: `backend/api/v1/publish_v2.py`
- Create: `backend/tasks/render_tasks.py`
- Create: `backend/tasks/publish_tasks.py`
- Test: `backend/tests/integration/test_publish_submission.py`

- [ ] **Step 1: Write the failing test**

```python
def test_publish_submission_requires_rendered_asset(client, auth_headers, draft_project):
    response = client.post(
        "/api/v1/publish/jobs",
        json={"project_id": draft_project.id, "publish_channel_id": "channel-1", "render_asset_id": None},
        headers={**auth_headers, "Idempotency-Key": "pub-1"},
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "missing_render_asset"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/integration/test_publish_submission.py -v`
Expected: FAIL because route/service are missing

- [ ] **Step 3: Write minimal implementation**

```python
# backend/api/v1/publish_v2.py
@router.post("/jobs")
def submit_publish_job(payload: PublishJobCreate, request: Request, db: Session = Depends(get_db)):
    if not payload.render_asset_id:
        return JSONResponse(status_code=400, content=error_response(code="missing_render_asset", message="Render asset is required", retryable=False, correlation_id=get_correlation_id()))
    preflight = ComplianceService(db).validate_publish(
        team_id=payload.team_id,
        user_id=request.state.user_id,
        platform=payload.platform,
        auth_mode=payload.auth_mode,
        publish_channel_id=payload.publish_channel_id,
    )
    if not preflight.allowed:
        return JSONResponse(status_code=400, content=error_response(code=preflight.error_code, message=preflight.message, retryable=False, correlation_id=get_correlation_id()))
    result = PublishService(db).submit_job(payload, idempotency_key=request.headers["Idempotency-Key"])
    return success_response(data=result, correlation_id=get_correlation_id())
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/integration/test_publish_submission.py -v`
Expected: PASS, including rejection of unsupported platform/auth/consent/permission cases

- [ ] **Step 5: Commit**

```bash
git add backend/models/timeline_project.py backend/models/timeline_snapshot.py backend/models/render_job.py backend/models/publish_channel.py backend/models/publish_job.py backend/models/publish_record.py backend/schemas/timeline.py backend/schemas/publish.py backend/services/timeline_service.py backend/services/publish_service.py backend/api/v1/timeline_v2.py backend/api/v1/publish_v2.py backend/tasks/render_tasks.py backend/tasks/publish_tasks.py backend/tests/integration/test_publish_submission.py
git commit -m "feat: add timeline render and publish workflows"
```

### Task 15: Rebuild the frontend route tree into the Cinematic Ops Console shell

**Files:**
- Create: `frontend/src/layouts/WorkspaceLayout.tsx`
- Create: `frontend/src/routes/AppRoutes.tsx`
- Modify: `frontend/src/App.tsx`
- Modify: `frontend/src/index.css`
- Create: `frontend/src/styles/tokens.css`
- Create: `frontend/src/styles/workbench.css`
- Create: `frontend/src/styles/panels.css`
- Test: `frontend/src/pages/WorkspacePage.test.tsx`

- [ ] **Step 1: Write the failing test**

```tsx
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import App from '../App'

test('workspace shell renders project rail and generation panel regions', () => {
  render(
    <MemoryRouter initialEntries={["/"]}>
      <App />
    </MemoryRouter>,
  )

  expect(screen.getByTestId('workspace-project-rail')).toBeInTheDocument()
  expect(screen.getByTestId('workspace-generation-panel')).toBeInTheDocument()
})
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd frontend && npm test -- WorkspacePage.test.tsx`
Expected: FAIL because test tooling/layout regions are missing

- [ ] **Step 3: Write minimal implementation**

```tsx
// frontend/src/layouts/WorkspaceLayout.tsx
export default function WorkspaceLayout() {
  return (
    <div className="workspace-shell">
      <aside data-testid="workspace-project-rail" />
      <main />
      <section data-testid="workspace-generation-panel" />
    </div>
  )
}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd frontend && npm test -- WorkspacePage.test.tsx`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add frontend/src/layouts/WorkspaceLayout.tsx frontend/src/routes/AppRoutes.tsx frontend/src/App.tsx frontend/src/index.css frontend/src/styles/tokens.css frontend/src/styles/workbench.css frontend/src/styles/panels.css frontend/src/pages/WorkspacePage.test.tsx
git commit -m "feat: add cinematic workspace shell"
```

### Task 16: Add frontend stores, API clients, and import/generation workbench panels

**Files:**
- Create: `frontend/src/types/api.ts`
- Create: `frontend/src/types/domain.ts`
- Create: `frontend/src/store/useAuthStore.ts`
- Create: `frontend/src/store/useWorkspaceStore.ts`
- Create: `frontend/src/store/useTaskExecutionStore.ts`
- Create: `frontend/src/services/httpClient.ts`
- Modify: `frontend/src/services/api.ts`
- Create: `frontend/src/services/authApi.ts`
- Create: `frontend/src/services/teamApi.ts`
- Create: `frontend/src/services/importApi.ts`
- Create: `frontend/src/services/generationApi.ts`
- Create: `frontend/src/components/imports/ImportRequestForm.tsx`
- Create: `frontend/src/components/imports/ImportHistoryPanel.tsx`
- Create: `frontend/src/components/analysis/TranscriptPanel.tsx`
- Create: `frontend/src/components/analysis/TagClusterPanel.tsx`
- Create: `frontend/src/components/generation/GenerationFlowPanel.tsx`
- Test: `frontend/src/components/imports/ImportRequestForm.test.tsx`
- Test: `frontend/src/components/generation/GenerationFlowPanel.test.tsx`

- [ ] **Step 1: Write the failing test**

```tsx
test('import request form submits public-link import payload', async () => {
  render(<ImportRequestForm projectId="project-1" />)

  await userEvent.type(screen.getByLabelText(/链接/i), 'https://youtube.com/watch?v=abc123')
  await userEvent.click(screen.getByRole('button', { name: /提交导入/i }))

  expect(mockSubmitImport).toHaveBeenCalledWith(expect.objectContaining({
    platform: 'youtube',
    auth_mode: 'public_link',
  }))
})
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd frontend && npm test -- ImportRequestForm.test.tsx GenerationFlowPanel.test.tsx`
Expected: FAIL because form/panel do not exist

- [ ] **Step 3: Write minimal implementation**

```tsx
// frontend/src/components/imports/ImportRequestForm.tsx
export function ImportRequestForm({ projectId }: { projectId: string }) {
  const [url, setUrl] = useState('')
  const onSubmit = () => submitImport({ project_id: projectId, platform: inferPlatform(url), source_url: url, auth_mode: 'public_link' })
  return <button onClick={onSubmit}>提交导入</button>
}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd frontend && npm test -- ImportRequestForm.test.tsx GenerationFlowPanel.test.tsx`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add frontend/src/types/api.ts frontend/src/types/domain.ts frontend/src/store/useAuthStore.ts frontend/src/store/useWorkspaceStore.ts frontend/src/store/useTaskExecutionStore.ts frontend/src/services/httpClient.ts frontend/src/services/api.ts frontend/src/services/authApi.ts frontend/src/services/teamApi.ts frontend/src/services/importApi.ts frontend/src/services/generationApi.ts frontend/src/components/imports/ImportRequestForm.tsx frontend/src/components/imports/ImportHistoryPanel.tsx frontend/src/components/analysis/TranscriptPanel.tsx frontend/src/components/analysis/TagClusterPanel.tsx frontend/src/components/generation/GenerationFlowPanel.tsx frontend/src/components/imports/ImportRequestForm.test.tsx frontend/src/components/generation/GenerationFlowPanel.test.tsx
git commit -m "feat: add import and generation workbench panels"
```

### Task 17: Add timeline, publish, settings, and UI acceptance checks to the workbench

**Files:**
- Create: `frontend/src/pages/ProjectWorkbenchPage.tsx`
- Create: `frontend/src/pages/ImportStudioPage.tsx`
- Create: `frontend/src/pages/ModelCenterPage.tsx`
- Create: `frontend/src/pages/PublishPage.tsx`
- Create: `frontend/src/pages/TeamSettingsPage.tsx`
- Create: `frontend/src/components/composition/CompositionDraftPanel.tsx`
- Create: `frontend/src/components/timeline/TimelineWorkbench.tsx`
- Create: `frontend/src/components/publish/PublishComposer.tsx`
- Create: `frontend/src/components/settings/ModelConfigPanel.tsx`
- Create: `frontend/src/components/settings/StorageConfigPanel.tsx`
- Modify: `frontend/src/pages/HomePage.tsx`
- Modify: `frontend/src/pages/ProjectDetailPage.tsx`
- Modify: `frontend/src/pages/SettingsPage.tsx`
- Test: `frontend/e2e/workspace-mvp.spec.ts`
- Create: `backend/tests/fixtures/transcript.json`
- Create: `backend/tests/fixtures/tag-set.json`

- [ ] **Step 1: Write the failing test**

```ts
import { test, expect } from '@playwright/test'

test('workspace mvp flow shows import, analysis, generation, timeline, and publish regions', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByTestId('workspace-project-rail')).toBeVisible()
  await expect(page.getByTestId('import-studio-panel')).toBeVisible()
  await expect(page.getByTestId('generation-flow-panel')).toBeVisible()
  await expect(page.getByTestId('timeline-workbench')).toBeVisible()
  await expect(page.getByTestId('publish-composer')).toBeVisible()
  await page.getByRole('link', { name: /新建项目|创建项目/i }).click()
  await expect(page.getByTestId('import-studio-panel')).toBeVisible()
  await page.keyboard.press('Tab')
  await expect(page.locator(':focus')).toBeVisible()
})
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd frontend && npx playwright test e2e/workspace-mvp.spec.ts`
Expected: FAIL because the views/test IDs do not exist

- [ ] **Step 3: Write minimal implementation**

```tsx
// frontend/src/components/timeline/TimelineWorkbench.tsx
export function TimelineWorkbench() {
  return <section data-testid="timeline-workbench">Timeline</section>
}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd frontend && npx playwright test e2e/workspace-mvp.spec.ts`
Expected: PASS, including project-to-import navigation, focus visibility, and full workspace region coverage

- [ ] **Step 5: Commit**

```bash
git add frontend/src/pages/ProjectWorkbenchPage.tsx frontend/src/pages/ImportStudioPage.tsx frontend/src/pages/ModelCenterPage.tsx frontend/src/pages/PublishPage.tsx frontend/src/pages/TeamSettingsPage.tsx frontend/src/components/composition/CompositionDraftPanel.tsx frontend/src/components/timeline/TimelineWorkbench.tsx frontend/src/components/publish/PublishComposer.tsx frontend/src/components/settings/ModelConfigPanel.tsx frontend/src/components/settings/StorageConfigPanel.tsx frontend/src/pages/HomePage.tsx frontend/src/pages/ProjectDetailPage.tsx frontend/src/pages/SettingsPage.tsx frontend/e2e/workspace-mvp.spec.ts
git commit -m "feat: add timeline publish and settings workspace screens"
```

## Chunk 6: Integration, Validation, and Release Baseline

### Task 18: Wire routers and startup path into one runnable backend with compatibility guardrails

**Files:**
- Modify: `backend/main.py`
- Modify: `backend/api/v1/__init__.py`
- Modify: `backend/tasks/__init__.py`
- Create: `backend/tests/integration/test_legacy_route_smoke.py`
- Test: `backend/tests/integration/test_auth_teams_projects.py`
- Test: `backend/tests/integration/test_import_submission.py`
- Test: `backend/tests/integration/test_generation_submission.py`
- Test: `backend/tests/integration/test_publish_submission.py`

- [ ] **Step 1: Write the failing test**

```python
def test_api_v1_router_exposes_stage1_routes(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200

    openapi = client.get("/openapi.json").json()
    assert "/api/v1/imports" in openapi["paths"]
    assert "/api/v1/generation/jobs" in openapi["paths"]
    assert "/api/v1/publish/jobs" in openapi["paths"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/integration/test_auth_teams_projects.py::test_api_v1_router_exposes_stage1_routes -v`
Expected: FAIL because routes are not all mounted

- [ ] **Step 3: Write minimal implementation**

```python
# backend/api/v1/__init__.py
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(team_router, prefix="/teams", tags=["teams"])
api_router.include_router(projects_v2_router, prefix="/projects-v2", tags=["projects-v2"])
api_router.include_router(imports_router, prefix="/imports", tags=["imports"])
api_router.include_router(generation_router, prefix="/generation", tags=["generation"])
api_router.include_router(publish_router, prefix="/publish", tags=["publish"])
```

```python
# backend/tests/integration/test_legacy_route_smoke.py
def test_existing_health_route_still_responds(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/integration -v`
Expected: PASS, including Stage 1 routes and retained legacy smoke checks

- [ ] **Step 5: Commit**

```bash
git add backend/main.py backend/api/v1/__init__.py backend/tasks/__init__.py backend/tests/integration/test_legacy_route_smoke.py backend/tests/integration/test_auth_teams_projects.py backend/tests/integration/test_import_submission.py backend/tests/integration/test_generation_submission.py backend/tests/integration/test_publish_submission.py
git commit -m "feat: wire stage1 backend routes with compatibility guardrails"
```

### Task 19: Validate frontend and backend together in Docker with observability baseline

**Files:**
- Modify: `docker-compose.yml`
- Modify: `backend/Dockerfile`
- Modify: `frontend/package.json`
- Create: `backend/observability/logging.py`
- Create: `backend/observability/metrics.py`
- Create: `backend/observability/alerts.py`
- Create: `backend/tests/unit/test_observability.py`
- Create: `frontend/src/test/setup.ts`
- Test: `frontend/e2e/workspace-mvp.spec.ts`

- [ ] **Step 1: Write the failing test**

```ts
test('frontend loads against docker backend health endpoint', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByText(/创作工作台|Workspace/i)).toBeVisible()
})
```

- [ ] **Step 2: Run test to verify it fails**

Run: `docker-compose up -d --build && cd frontend && npx playwright test e2e/workspace-mvp.spec.ts`
Expected: FAIL until Docker wiring and frontend startup are complete

- [ ] **Step 3: Write minimal implementation**

```yaml
# docker-compose.yml
services:
  postgres:
    image: postgres:16
  redis:
    image: redis:7
  backend:
    build: ./backend
    depends_on: [postgres, redis]
  worker:
    build: ./backend
    command: celery -A core.celery_app worker --loglevel=info
    depends_on: [backend, redis]
  frontend:
    build: ./frontend
    depends_on: [backend]
```

```python
# backend/observability/metrics.py
TASK_HEARTBEAT_TIMEOUT_SECONDS = 120


def task_timeout_threshold() -> int:
    return TASK_HEARTBEAT_TIMEOUT_SECONDS
```

```python
# backend/observability/alerts.py
IMPORT_FAILURE_ALERT_THRESHOLD = 0.05
GENERATION_FAILURE_ALERT_THRESHOLD = 0.05
RENDER_FAILURE_ALERT_THRESHOLD = 0.03
PUBLISH_FAILURE_ALERT_THRESHOLD = 0.02
```

- [ ] **Step 4: Run test to verify it passes**

Run: `docker-compose up -d --build && cd frontend && npx playwright test e2e/workspace-mvp.spec.ts && cd ../backend && pytest tests/unit/test_observability.py -v`
Expected: PASS, including heartbeat timeout threshold and alert threshold verification

- [ ] **Step 5: Commit**

```bash
git add docker-compose.yml backend/Dockerfile backend/observability/logging.py backend/observability/metrics.py backend/observability/alerts.py backend/tests/unit/test_observability.py frontend/package.json frontend/src/test/setup.ts frontend/e2e/workspace-mvp.spec.ts
git commit -m "feat: add dockerized stage1 runtime and observability validation"
```

### Task 20: Run full validation suite and capture readiness

**Files:**
- Modify: `README.md`
- Modify: `docs/superpowers/specs/2026-03-21-media-creator-platform-design.md` (only if implementation clarifies constraints; otherwise do not touch)

- [ ] **Step 1: Run backend unit and integration tests**

Run: `cd backend && pytest tests/unit tests/integration -v`
Expected: PASS

- [ ] **Step 2: Run frontend component tests**

Run: `cd frontend && npm test -- --run`
Expected: PASS

- [ ] **Step 3: Run frontend E2E test**

Run: `cd frontend && npx playwright test e2e/workspace-mvp.spec.ts`
Expected: PASS

- [ ] **Step 4: Update root README with exact Stage 1 startup/test commands**

```md
## Stage 1 Creator MVP

### Start
```bash
docker-compose up -d --build
```

### Test
```bash
cd backend && pytest tests/unit tests/integration -v
cd frontend && npm test -- --run
cd frontend && npx playwright test e2e/workspace-mvp.spec.ts
```
```

- [ ] **Step 5: Commit**

```bash
git add README.md
git commit -m "docs: document stage1 startup and validation"
```

## Review and Execution Notes

- Use `@superpowers:test-driven-development` for each implementation task.
- Use `@superpowers:requesting-code-review` after each meaningful code chunk.
- Use the Python reviewer and code reviewer agents after backend code changes.
- Use the security reviewer after auth, credential, import, and publish code changes.
- Use the e2e runner after the frontend workbench is wired.
- Keep old routes alive only when needed for incremental migration; prefer adding new Stage 1 routes over mutating fragile existing endpoints until parity is proven.
- Do not merge Sub-project B or C work into this branch.
