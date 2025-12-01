Set-Location $CURRENT_PROJECT_ROOT
writedebug "=>fetch-data.ps1: Current Directory: $(Get-Location)"

# powershell.exe -executionpolicy unrestricted -command .\Activate.ps1 -Scope CurrentUser
# powershell.exe -executionpolicy unrestricted -command .\Activate.ps1 -Scope CurrentUser

# .venv_portfolio\Scripts\Activate.ps1
# .venv\Scripts\python.exe portfolio\main.py fetch
python portfolio\main.py fetch
