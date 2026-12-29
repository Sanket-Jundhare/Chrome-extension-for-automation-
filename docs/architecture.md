# OneClick AI Architecture — MVP

## Current implementation
- Next.js dashboard
- Chrome MV3 content-script recorder
- FastAPI REST API
- SQLAlchemy persistence
- Workflow DSL v1
- Local Playwright execution

## Trust boundaries
1. Chrome extension captures only limited event metadata.
2. Password and input values are not recorded.
3. Backend accepts only explicitly supported DSL actions.
4. Replay URLs are restricted by `ALLOWED_REPLAY_HOSTS`.
5. Runner executes locally; never expose it publicly in this MVP.

## Planned evolution
- Recording session ownership and authentication
- Local agent with device identity and outbound WebSocket
- Cloud worker isolated per execution
- Credential references via OS/cloud secret vault
- Snapshot and semantic diff service
- Scheduling and notification service
- Workflow versioning and approval gates
