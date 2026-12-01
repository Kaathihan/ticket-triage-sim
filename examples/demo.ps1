$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $ScriptDir

$Cli = Get-Command ticket-triage-sim -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source
if (-not $Cli) {
    $VenvCli = Join-Path $RepoRoot ".venv\Scripts\ticket-triage-sim.exe"
    if (Test-Path $VenvCli) {
        $Cli = $VenvCli
    } else {
        Write-Error "ticket-triage-sim not found in PATH or $VenvCli"
        exit 1
    }
}

$TmpDir = Join-Path ([System.IO.Path]::GetTempPath()) ("ticket-triage-sim-demo-" + [System.Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $TmpDir | Out-Null

try {
    Push-Location $TmpDir
    & $Cli init-sample --out-dir .
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    & $Cli simulate --tickets tickets.json --slas slas.json --rules rules.json --md triage-report.md
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    Write-Host "`nGenerated files in ${TmpDir}:"
    Get-ChildItem $TmpDir | Format-Table Name, Length
    Write-Host "`nPreview of triage-report.md:"
    Get-Content (Join-Path $TmpDir "triage-report.md") -TotalCount 25
}
finally {
    Pop-Location -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force $TmpDir -ErrorAction SilentlyContinue
}
