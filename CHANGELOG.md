# Changelog

## 1.1.0

### Added
- `POST /forget` deletes the facts, threads and ratings of some owners, and the facts and ratings that are older than some days.

### Changed
- An error is one sentence that says what to do. The log has the details.

### Security
- A text or a list over the limit gets a 422 before any work starts.
- Current packages: `langchain-core` 1.x, `langgraph` 1.x and the MLflow 3 client.
- Facts and threads belong to one person or one run of a project (`X-Evenbeam-Owner`). A fact that was saved before has no owner and is not read again.
- Facts do not go to the log.
- Facts, threads and ratings of one project are not visible in another.

## 1.0.0 (2026-12-22)

### Changed
- Renamed to Evenbeam: the repository and the package are `evenbeam-memory` (was `memory-lab`). The lab uses `evenbeam_sdk` (was `llmops_common`). The compose service name does not change.
- README: the current API and the Studio nodes, in plain technical English.

