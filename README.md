# InfraSentinel AI

**Can we prove that replication recovered after a change?**

A Windows administrator may have a replication error, a failed DNS lookup and a second report that omits the affected server. A shorter error list alone cannot answer that question.

InfraSentinel AI is a planned portable Windows application for Active Directory administrators, Windows operations teams and support engineers. It will connect findings to source observations and produce a management summary alongside technical evidence.

**Status — BUILD.** IS-007 packages the local dashboard shell for Windows. IS-008 adds [JSON v1 evidence and local snapshots](docs/evidence-v1.md) for Python callers. The connection indicator describes the local service only. Dashboard assessments, findings, reports and collection remain unavailable. No release has been published.

## Run the dashboard on Windows

**Portable folder.** Keep `InfraSentinel-AI.exe` and the entire `_internal` directory together. Open PowerShell in the copied folder and run

```powershell
.\InfraSentinel-AI.exe
```

**Build from source.** After [development setup](#windows-development-setup), run the following in the repository root. Stop any previous copy first. The command replaces the generated `dist\InfraSentinel-AI` folder. Keep personal files outside it.

```powershell
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm .\packaging\InfraSentinel-AI.spec
```

See the [packaging guide](packaging/README.md) for rebuilds, verification and troubleshooting. Local checks cover Windows 11 x64 on the development machine. Clean offline Windows without Python, Windows 10 Home and Windows Server remain unverified.

**Python fallback.** From the repository root with the same development setup, run

```powershell
.\.venv\Scripts\python.exe .\src
```

Keep PowerShell open. The launcher selects an available port on `127.0.0.1` (this computer only) and opens the default browser after startup. Use a current browser with JavaScript enabled. Wait for **Local service connected**. Dashboard, New Assessment and Recovery Verification move focus between sections. **Planned** modes and **Later** navigation items are informational. All ten indicators start at **Not assessed**.

Choose **Exit** and confirm to stop the service, then close the tab. Closing the tab alone leaves the service running. Press **Ctrl+C** in the launch window to stop it if the tab is lost. For service-only checks append `--no-browser` and stop with Ctrl+C. This option does not issue an interactive session link.

If **Reconnecting** appears, keep the tab open. The dashboard retains its session and retries the connection after 1, 2 and 4 seconds. Each request has a five-second timeout. After three unsuccessful retries, choose **Retry connection** to check again. **Exit** remains available. If you see **Shutdown unconfirmed**, check PowerShell and use Ctrl+C if the service is still running. Retrying the connection only checks the service. It never repeats shutdown.

For **Session rejected** or a lost tab, stop any running service and relaunch. If the default browser handoff stalls for ten seconds, the launcher stops the local service and reports the timeout. Close any late tab, check the default browser and relaunch. Ctrl+C also works while the browser is opening.

Use a trusted single-user Windows session. The browser removes the one-time launch code from the address bar and keeps the session only in memory. Do not share the launch URL. Refreshing or duplicating the tab cannot start another session. Stop the service and rerun the command to reconnect. If startup fails, check the default browser, local application permissions and files under `_internal\infrasentinel\web` (portable) or `src\infrasentinel\web` (source). Local binding cannot protect against hostile software on the same machine.

## Run the automated checks

From the same folder run

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

To check only the evidence contracts and storage, run `.\.venv\Scripts\python.exe -m pytest -q tests/test_models.py tests/test_store.py`. These checks use fictional data and temporary storage. Application snapshots belong under `%LOCALAPPDATA%\InfraSentinel-AI\snapshots\v1` in separate synthetic and operational folders. They persist until manually removed. See [retention and removal](docs/evidence-v1.md#storage-and-removal).

Tests use synthetic requests in memory and temporary loopback listeners. They require local socket access. Browser interaction tests use an isolated headless Chrome, Chromium or Edge profile and skip if no supported browser is found. A 30-second per-test timeout ends a stalled run. See the [shell review record](evidence/lifecycle-register.md#is-006d1-pr-2-review) for results. Manually verify default browser handoff, keyboard navigation, display scaling, Exit and Ctrl+C as a standard user with internet disconnected. Check that browser requests stay on the selected local origin. Run the [post-build checks](packaging/README.md#check-the-build) separately against a fresh package. Complete offline workflows remain pending.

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

The [IS-005 checks](evidence/lifecycle-register.md#is-005-development-environment) used Windows 11 x64 and pip 25.0.1. Windows 10 Home x64 remains a target awaiting verification. Return to [Run the dashboard](#run-the-dashboard-on-windows) after setup.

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

Public examples must be synthetic. Keep operational exports and reports in their approved environment. A pass will apply only to assessed checks. Final packaging, performance, wider Windows compatibility and real environment behavior await validation.

[Requirements](docs/requirements.md) · [Architecture](docs/architecture.md) · [Decisions](docs/decisions.md) · [Roadmap](docs/roadmap.md) · [Traceability](docs/traceability.md) · [Evidence procedures](evidence/README.md) · [Lifecycle register](evidence/lifecycle-register.md)
