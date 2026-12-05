param(
    [string]$PlaywrightModules = 'test-results/ui-tools/node_modules',
    [string]$Output = 'test-results/integration-browser-final',
    [int]$Port = 18036,
    [string]$MySqlEvidence = '',
    [string]$MySqlUrl = 'http://127.0.0.1:18035'
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Push-Location $projectRoot
$fixtureProcess = $null
$previousNodePath = $env:NODE_PATH
try {
    $pythonPath = Join-Path $projectRoot '.venv/Scripts/python.exe'
    $env:NODE_PATH = (Resolve-Path -LiteralPath $PlaywrightModules).Path
    $statePath = 'test-results/browser-state-' + [guid]::NewGuid().ToString('N') + '.json'
    $stdoutPath = $statePath + '.stdout.log'
    $stderrPath = $statePath + '.stderr.log'
    $fixtureProcess = Start-Process -FilePath $pythonPath -ArgumentList @(
        '-m', 'scripts.browser_fixture', '--state', $statePath, '--port', $Port
    ) -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput $stdoutPath -RedirectStandardError $stderrPath
    $ready = $false
    $deadline = (Get-Date).AddSeconds(30)
    while ((Get-Date) -lt $deadline) {
        if ($fixtureProcess.HasExited) { throw "Fixture exited. See $stderrPath" }
        if (Test-Path -LiteralPath $statePath) {
            try {
                $health = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/api/health" -TimeoutSec 2
                if ($health.ready) { $ready = $true; break }
            } catch { }
        }
        Start-Sleep -Milliseconds 250
    }
    if (-not $ready) { throw "Fixture not ready. See $stderrPath" }
    & node scripts/browser_acceptance.cjs --state $statePath --output $Output --python $pythonPath
    if ($LASTEXITCODE -ne 0) { throw 'Browser fixture acceptance failed.' }
    if ($MySqlEvidence) {
        & node scripts/browser_mysql.cjs --base-url $MySqlUrl --evidence $MySqlEvidence
        if ($LASTEXITCODE -ne 0) { throw 'MySQL browser acceptance failed.' }
    }
} finally {
    if ($fixtureProcess -and -not $fixtureProcess.HasExited) { Stop-Process -Id $fixtureProcess.Id }
    $env:NODE_PATH = $previousNodePath
    Pop-Location
}
