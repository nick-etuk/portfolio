# $CURRENT_PROJECT_ROOT = Split-Path -Parent $MyInvocation.MyCommand.Definition
$CURRENT_PROJECT_ROOT = 'F:\repos\portfolio'
writedebug "=>fetch-data.ps1: CURRENT_PROJECT_ROOT: $CURRENT_PROJECT_ROOT"
Set-Location $CURRENT_PROJECT_ROOT

# powershell.exe -executionpolicy unrestricted -command .\Activate.ps1 -Scope CurrentUser

# .venv_portfolio\Scripts\Activate.ps1
# .venv\Scripts\python.exe portfolio\main.py fetch
python portfolio\main.py fetch
