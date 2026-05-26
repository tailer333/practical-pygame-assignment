# Скрипт первичной публикации (запустите в PowerShell из корня проекта)
Set-Location $PSScriptRoot\..

python -m py_compile main.py player.py database.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if (-not (Test-Path .git)) { git init }
git add .
git commit -m "Практическое задание: PyGame игра с SQLite рекордами" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Коммит пропущен (возможно, уже создан)."
}

$repo = "practical-pygame-assignment"
gh auth status 2>$null
if ($LASTEXITCODE -eq 0) {
    gh repo create $repo --public --source=. --remote=origin --push
    gh repo view --web
} else {
    Write-Host @"

GitHub CLI не авторизован. Выполните:
  gh auth login
  git remote add origin https://github.com/ВАШ_ЛОГИН/$repo.git
  git branch -M main
  git push -u origin main

Или создайте репозиторий на https://github.com/new и привяжите remote вручную.
"@
}
