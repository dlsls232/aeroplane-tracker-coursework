# Aeroplane Tracker

Coursework project: a Python application for tracking aircraft using the OpenSky Network API.

## Project contents

- `src/aeroplane_tracker/` — application source code
- `tests/` — automated tests
- `docs/` — architecture and coursework documentation
- `requirements.txt` — runtime dependencies
- `requirements-dev.txt` — development and test dependencies

## Setup

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
```

Run the tests:

```bash
pytest
```

See the coursework report in `docs/` for the detailed description, architecture, and test results.
