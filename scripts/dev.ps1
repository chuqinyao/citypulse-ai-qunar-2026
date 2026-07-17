$ErrorActionPreference = "Stop"
$ProjectDir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
if (-not (Test-Path "$ProjectDir\.venv")) {
  py -3.12 -m venv "$ProjectDir\.venv"
  & "$ProjectDir\.venv\Scripts\pip.exe" install -r "$ProjectDir\backend\requirements.txt"
}
if (-not (Test-Path "$ProjectDir\frontend\node_modules")) {
  Push-Location "$ProjectDir\frontend"; npm install; Pop-Location
}
if (-not (Test-Path "$ProjectDir\data\demo\city_signals.csv")) {
  & "$ProjectDir\.venv\Scripts\python.exe" "$ProjectDir\scripts\generate_demo_data.py"
  & "$ProjectDir\.venv\Scripts\python.exe" "$ProjectDir\scripts\run_backtest.py"
}
Start-Process -NoNewWindow -FilePath "$ProjectDir\.venv\Scripts\uvicorn.exe" -ArgumentList "app.main:app --reload --port 8000" -WorkingDirectory "$ProjectDir\backend"
Push-Location "$ProjectDir\frontend"; npm run dev; Pop-Location

