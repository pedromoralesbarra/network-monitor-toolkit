# Security Policy

## Supported Versions

The `main` branch receives security updates.

## Reporting a Vulnerability

Do not publish secrets, tokens, database files, generated reports, or private network information in public issues.

If you find a vulnerability, report it privately to the repository owner and include:

- affected repository and branch
- steps to reproduce
- expected and actual behavior
- logs without credentials, tokens, or private data

## Security Controls

- API endpoints that create or read monitor data can be protected with `NETWORK_MONITOR_API_KEY`.
- API keys are read from environment variables and are never stored in code.
- Database writes use parameterized SQLite queries.
- The monitor uses Python networking libraries and does not execute shell commands.
- Generated reports are written only under the `reports/` directory.
- Runtime data, reports, `.env`, databases, caches, and virtual environments are ignored by Git.
- GitHub Actions uses read-only repository permissions.
- `pip-audit` checks runtime and development dependencies in CI.
- Dependabot checks Python dependencies and GitHub Actions weekly.

## Operational Notes

- Set `NETWORK_MONITOR_API_KEY` before exposing the API outside localhost.
- Keep `NETWORK_MONITOR_DB_PATH` as a safe relative path such as `data/network_monitor.db`.
- Rotate any token immediately if it is accidentally committed.
