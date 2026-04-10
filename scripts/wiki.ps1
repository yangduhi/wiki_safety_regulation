[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("frontmatter", "links", "provenance", "boundaries", "lint", "index", "operations-index", "verify")]
    [string]$Command
)

$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$VenvPython = Join-Path $RepoRoot ".venv\\Scripts\\python.exe"
$HarnessScripts = Join-Path $RepoRoot "harness\\scripts"

if (-not (Test-Path $VenvPython)) {
    throw "Virtual environment not found at .venv. Run .\\scripts\\bootstrap.ps1 first."
}

function Invoke-HarnessScript {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ScriptName
    )

    $ScriptPath = Join-Path $HarnessScripts $ScriptName
    Write-Host "Running $ScriptName"
    & $VenvPython $ScriptPath --project-root $RepoRoot
    if ($LASTEXITCODE -ne 0) {
        throw "$ScriptName failed with exit code $LASTEXITCODE."
    }
}

switch ($Command) {
    "frontmatter" {
        Invoke-HarnessScript "check_frontmatter.py"
    }
    "links" {
        Invoke-HarnessScript "check_wikilinks.py"
    }
    "provenance" {
        Invoke-HarnessScript "check_provenance.py"
    }
    "boundaries" {
        Invoke-HarnessScript "check_layer_boundaries.py"
    }
    "lint" {
        Invoke-HarnessScript "check_frontmatter.py"
        Invoke-HarnessScript "check_wikilinks.py"
        Invoke-HarnessScript "check_provenance.py"
        Invoke-HarnessScript "check_layer_boundaries.py"
    }
    "index" {
        Invoke-HarnessScript "build_index.py"
    }
    "operations-index" {
        Invoke-HarnessScript "build_operations_index.py"
    }
    "verify" {
        Invoke-HarnessScript "check_frontmatter.py"
        Invoke-HarnessScript "check_wikilinks.py"
        Invoke-HarnessScript "check_provenance.py"
        Invoke-HarnessScript "check_layer_boundaries.py"
        Invoke-HarnessScript "build_index.py"
        Invoke-HarnessScript "build_operations_index.py"
    }
}
