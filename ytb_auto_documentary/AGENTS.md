# AGENTS

## Project goals
- Build a production-ready PySide6 desktop studio for AI-assisted cinematic documentary workflows.
- Prioritize reliability: checkpoints, retries, resumability, logging, worker isolation.

## Architecture rules
- Keep domain logic in `services/`, persistence in `database/`, orchestration in `core/`, UI in `ui/`.
- No business logic in widgets.
- Every pipeline phase must be idempotent and checkpoint-aware.

## Coding standards
- Python 3.11+, type hints, dataclasses/pydantic for schemas.
- Small modules; avoid god files.
- Use structured logging; never print in production paths.

## Testing commands
- `python -m compileall .`
- `python app.py --headless-smoke`

## Logging rules
- App logs: `logs/app.log`; project logs under `projects/<id>/logs/`.
- Include phase, project_id, retry_count in logs.

## Checkpoint rules
- Persist checkpoint state after each phase.
- Resume must skip completed phases and continue safely.

## Threading rules
- Long tasks run via QThread workers only.
- UI updates through Qt signals; never block the main thread.

## API key safety
- Load from env/config; redact on display and logs.
- Never commit real secrets.

## Development phases
- Implement phases 1..12 in pipeline service stubs + executable flow.

## Definition of done
- App launches, creates project, runs pipeline (mock mode), writes outputs, and can render preview/final command plans.
