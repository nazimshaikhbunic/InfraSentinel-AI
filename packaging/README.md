# Portable Windows shell

IS-007B implements [ADR-07](../docs/decisions.md) for the dashboard only. The owner can review this local build on Windows 11 x64. A current default browser with JavaScript and permission to use loopback are required. The bundle supplies Python and needs no installer, elevation, Git, editor or external service by design. A clean disconnected standard-user run without developer tools is still pending. Windows 10 Home and Windows Server are unverified. No signing or release claim.

## Build or rebuild

Use Windows PowerShell 5.1 in the repository root after [development setup](../README.md#windows-development-setup). Use the existing 64-bit Python 3.13.3 environment with both pinned manifests, including PyInstaller 6.22.3. No activation, script policy change or download is needed in a prepared environment.

Stop the previous copy. Keep personal files out of `build\InfraSentinel-AI` and `dist\InfraSentinel-AI`. PyInstaller uses the first for intermediate files and **replaces the second** without prompting. Repeat these commands after source or asset changes.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Check the pinned environment.' }
& $py -m PyInstaller --noconfirm .\packaging\InfraSentinel-AI.spec
if ($LASTEXITCODE -ne 0) { throw 'Build failed. Do not use older output.' }
```

The [spec](InfraSentinel-AI.spec) follows imports from `src\__main__.py`. The pinned hooks handle multiprocessing and dynamic server imports. Only the three named dashboard files are added as application data. Their location beside the packaged API module matches its module-relative lookup in Python. Update the list and tests when adding required assets. The console stays available for errors and Ctrl+C. The helper dispatches through `freeze_support()` before launcher import.

## Check the build

```powershell
$folder = '.\dist\InfraSentinel-AI'
$exe = Join-Path $folder 'InfraSentinel-AI.exe'
(Get-Item -LiteralPath $exe).Length
Get-ChildItem -LiteralPath $folder -File -Recurse -Force | Measure-Object Length -Sum
Get-FileHash -LiteralPath $exe -Algorithm SHA256
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q -s .\packaging\test_portable.py
```

The hash identifies this executable only. Rebuilds can differ and a matching executable alone says nothing about missing or altered supporting files. The [post-build tests](test_portable.py) run separately so a source-only checkout never needs a binary. They use disposable copies, an unrelated working directory, local numeric listener inspection, loopback HTTP and a private Windows console. They check a missing script, readiness, asset bytes, denied access, Ctrl+C and listener closure. Run them only against your trusted local build. See [measured results](../evidence/lifecycle-register.md#is-007b-portable-shell).

## Move, launch and stop

Copy the entire `dist\InfraSentinel-AI` directory into a new empty destination. Do not merge builds. The executable needs the sibling `_internal` directory for the interpreter, native libraries, package metadata and web files. Preserve all names and subdirectories. From the repository root, this example copies to a fresh temporary location with spaces and runs from another directory.

```powershell
$copy = Join-Path $env:TEMP ("InfraSentinel review " + [guid]::NewGuid())
Copy-Item -LiteralPath '.\dist\InfraSentinel-AI' -Destination $copy -Recurse
$portable = Join-Path $copy 'InfraSentinel-AI.exe'
& $portable
```

Keep the console open. Expect one dashboard and **Local service connected**. Confirm **Exit**, wait for the PowerShell prompt, then close the tab. Closing the tab alone leaves the service running. To stop without the tab press **Ctrl+C** in the console. For a separate service-only test run `& $portable --no-browser`. Expect no tab and stop with Ctrl+C. After either run, check for leftover copies with

```powershell
Get-Process -Name 'InfraSentinel-AI' -ErrorAction SilentlyContinue | Select-Object Id, Path
```

With no other instances running, expect no rows. Leave user-owned browsers and other applications alone. Only discard the temporary copy after review. For keyboard, recovery and session guidance see [running the dashboard](../README.md#run-the-dashboard-on-windows).

## Troubleshooting

- **Missing files or Python DLL error.** Launch from PowerShell to keep errors visible. Check `_internal\python313.dll` and `_internal\infrasentinel\web` for `index.html`, `dashboard.css` and `dashboard.js`. Restore the entire folder from the same trusted build or rebuild and retest. Avoid individual DLL downloads.
- **Build or import error.** Check the pinned versions and inspect `build\InfraSentinel-AI\warn-InfraSentinel-AI.txt` locally. It can contain private paths. Optional platform modules and unused backends appear there too. The current Windows zoneinfo hook warns about absent `tzdata`. The shell does no named time-zone lookup. Reassess before adding such functionality.
- **Launch blocked or no tab.** Check application permissions and the default browser. Try service-only mode to isolate browser issues. Respect local controls and stop if blocked. Use the [Python fallback](../README.md#run-the-dashboard-on-windows) in an approved development environment. Never share a launch URL or session value.

Final release checks still require the completed application, including demo and report resources, on a clean offline machine. See [T01, T12 and T13](../docs/test-plan.md).
