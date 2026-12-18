<#
.SYNOPSIS
  Sets up this repository's local RAG MCP server for GitHub Copilot Chat on Windows.
.DESCRIPTION
  Creates/reuses .venv, installs the project, and adds/updates the Team Knowledge Assistant
  server in the current user's native Copilot MCP config. It does not start a web server,
  upload documents, or index documents. Run index_project_documents from Copilot Chat after
  placing approved source documents in knowledge_sources/Insight or knowledge_sources/Review.
.EXAMPLE
  .\scripts\setup-copilot-mcp.ps1
#>
[CmdletBinding()]
param(
    [switch]$SkipInstall
)

$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location -LiteralPath $projectRoot

Write-Host ''
Write-Host 'Team Knowledge Assistant - Copilot MCP setup' -ForegroundColor Cyan
Write-Host "Repository: $projectRoot"

# Create a project-local virtual environment if this checkout does not have one yet.
$venvPython = Join-Path $projectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $venvPython)) {
    $pyLauncher = Get-Command 'py' -ErrorAction SilentlyContinue
    if ($pyLauncher) {
        & $pyLauncher.Source -3 -m venv (Join-Path $projectRoot '.venv')
    }
    else {
        $pythonCommand = Get-Command 'python' -ErrorAction SilentlyContinue
        if (-not $pythonCommand) {
            throw 'Python 3.11+ was not found. Install Python and ensure the py launcher or python command is on PATH, then rerun this script.'
        }
        & $pythonCommand.Source -m venv (Join-Path $projectRoot '.venv')
    }
    if ($LASTEXITCODE -ne 0) {
        throw 'Could not create .venv. Check that Python 3.11+ is installed.'
    }
}

# Ensure this repo's supported Python version is available.
& $venvPython -c "import sys; print('Python', sys.version.split()[0]); raise SystemExit(0 if sys.version_info >= (3, 11) else 1)"
if ($LASTEXITCODE -ne 0) {
    throw 'This project requires Python 3.11 or newer. Recreate .venv with a supported interpreter, then rerun the script.'
}

if (-not $SkipInstall) {
    Write-Host 'Installing the MCP server and document-parser dependencies...' -ForegroundColor DarkCyan
    & $venvPython -m pip install -e .
    if ($LASTEXITCODE -ne 0) {
        throw 'Dependency installation failed. Review the pip output and rerun this script.'
    }
}

# Ensure the two allowed project source roots exist.
$insightRoot = Join-Path $projectRoot 'knowledge_sources\Insight'
$reviewRoot = Join-Path $projectRoot 'knowledge_sources\Review'
New-Item -ItemType Directory -Force -Path $insightRoot, $reviewRoot | Out-Null

# Build native Copilot MCP config in the user's Copilot home. Merge existing servers rather
# than deleting the user's other MCP server entries.
$copilotHome = if ($env:COPILOT_HOME) { $env:COPILOT_HOME } else { Join-Path $HOME '.copilot' }
New-Item -ItemType Directory -Force -Path $copilotHome | Out-Null
$configPath = Join-Path $copilotHome 'mcp-config.json'
$servers = [ordered]@{}

if (Test-Path -LiteralPath $configPath) {
    try {
        $existingConfig = Get-Content -LiteralPath $configPath -Raw | ConvertFrom-Json
        if ($existingConfig.mcpServers) {
            foreach ($serverProperty in $existingConfig.mcpServers.PSObject.Properties) {
                $servers[$serverProperty.Name] = $serverProperty.Value
            }
        }
    }
    catch {
        throw "Could not parse existing Copilot MCP config at '$configPath'. Back it up or repair its JSON, then rerun. No config was written. Details: $($_.Exception.Message)"
    }
}

$servers['teamKnowledgeAssistant'] = [ordered]@{
    type    = 'stdio'
    command = $venvPython
    args    = @((Join-Path $projectRoot 'scripts\copilot_mcp.py'))
    tools   = @('index_project_documents', 'search_product_docs', 'list_project_documents')
}
$config = [ordered]@{ mcpServers = $servers }
$json = $config | ConvertTo-Json -Depth 20
[System.IO.File]::WriteAllText($configPath, $json, [System.Text.UTF8Encoding]::new($false))

Write-Host ''
Write-Host 'Setup complete.' -ForegroundColor Green
Write-Host "Copilot config: $configPath"
Write-Host "Insight sources: $insightRoot"
Write-Host "Review sources:  $reviewRoot"
Write-Host ''
Write-Host 'Next steps:' -ForegroundColor Cyan
Write-Host '  1. Put approved PDF, DOCX, or DOC files in the project source folders.'
Write-Host '     Recommended: <Project>\<Feature>\<Document type>\<file>'
Write-Host '  2. Reload the VS Code window or restart the Copilot Chat session so it reads the MCP config.'
Write-Host '  3. Allow/start teamKnowledgeAssistant if Copilot asks for server trust.'
Write-Host '  4. In Copilot Chat, ask: Use Team Knowledge Assistant to index the Insight documents.'
Write-Host '  5. Ask a project question and confirm Copilot called search_product_docs.'
Write-Host '  6. Re-run index_project_documents after adding or changing files.'
Write-Host ''
Write-Host 'RAG flow: source files -> local extraction/chunking/index -> BM25 search -> cited excerpts -> Copilot writes the answer.'
Write-Host 'MCP transport: stdio (Copilot launches the local Python process; no web server is required).'
Write-Host 'Privacy: retrieved excerpts are sent in the Copilot conversation. Follow your organization policy; do not index personal IDs, offer letters, or unapproved confidential documents.' -ForegroundColor Yellow
Write-Host 'Legacy .doc needs LibreOffice; scanned PDFs need OCR before indexing.'
