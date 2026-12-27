# InfraSentinel AI

**Can we prove that replication recovered after a change?**

A Windows administrator may have a replication error, a failed DNS lookup and a second report that omits the affected server. A shorter error list alone cannot answer that question.

InfraSentinel AI is a planned portable Windows application for Active Directory administrators, Windows operations teams and support engineers. It will connect findings to source observations and produce a management summary alongside technical evidence.

**Status — BUILD.** IS-005 established the Python development environment. The application, collector and portable package are still pending.

## Windows development setup

Use 64-bit Python 3.13.3 with pip and Windows PowerShell 5.1. Open PowerShell in the repository folder containing this README. Package downloads require access to PyPI during setup. The planned application must work offline.

1. Check that Python reports 3.13.3 and 64 bits. If it differs, select the correct interpreter before continuing.

   ```powershell
   python -c "import platform, struct; print(platform.python_version(), struct.calcsize('P') * 8)"
   ```

2. Run this once if the project has no `.venv` folder. It creates a private package directory for this checkout.

   ```powershell
   python -m venv .venv
   ```

3. Use the environment's Python directly. No activation or execution policy change is needed. Set `$py` again in each new PowerShell session.

   ```powershell
   $py = '.\.venv\Scripts\python.exe'
   & $py -c "import sys; print(sys.executable, sys.prefix != sys.base_prefix)"
   & $py -m pip --version
   ```

   Look for paths inside this project's `.venv` and a result of `True` before installing anything.

4. Install the development set, which includes [runtime packages](requirements.txt) plus [testing and packaging tools](requirements-dev.txt). Each `==` fixes the version, including packages required by other packages. The binary option uses prebuilt distributions.

   ```powershell
   & $py -m pip install --only-binary=:all: -r requirements-dev.txt
   & $py -m pip check
   & $py -c "import fastapi, uvicorn, pydantic, pytest, httpx, PyInstaller; print('Imports OK')"
   & $py -m pytest --version
   & $py -m PyInstaller --version
   & $py -m pip freeze
   ```

   Expect `No broken requirements found.` and `Imports OK`. Compare the final list with both files. If a connection error precedes a missing package message, check approved package access before changing versions.

The [IS-005 checks](evidence/lifecycle-register.md#is-005-development-environment) used Windows 11 x64 and pip 25.0.1. Windows 10 Home x64 remains a target awaiting verification. These steps validate dependencies only. There is no application launch command yet.

## What recovery should look like

In the fictional Northstar scenario, a branch controller reports replication error 8524. A partner DNS alias lookup fails and an independent PTR record is missing. After an administrator acts outside the application, a newer successful replication attempt can verify recovery for that relationship. The PTR finding stays open. If the branch controller disappears from the second export, recovery remains unverified.

## Planned modes

| Mode | Input |
| --- | --- |
| Demo | Bundled fictional cases, usable without Active Directory |
| Offline Import | Supported local exports from a previous assessment |
| Limited Live Assessment | Read-only PowerShell 5.1 observations from explicitly approved internal targets |

The local browser dashboard will show coverage, severity, evidence, probable explanations, administrator guidance and before-and-after results. Python will convert inputs to one evidence format. Transparent rules will evaluate replication, relevant DNS, reverse mappings, advertising, SYSVOL and NETLOGON.

## Privacy and limits

The target release is a Windows executable with supporting resources and a documented Python fallback. Demo and import should need neither elevation nor internet. Live collection requires separately approved internal access and local prerequisites. No cloud AI, telemetry, stored credentials or automatic remediation is planned.

Public examples must be synthetic. Keep operational exports and reports in their approved environment. A pass will apply only to assessed checks. Packaging, performance, Windows compatibility and real environment behavior await validation.

[Requirements](docs/requirements.md) · [Architecture](docs/architecture.md) · [Decisions](docs/decisions.md) · [Roadmap](docs/roadmap.md) · [Traceability](docs/traceability.md) · [Evidence procedures](evidence/README.md) · [Lifecycle register](evidence/lifecycle-register.md)
