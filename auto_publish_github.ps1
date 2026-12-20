# DRHAODUONG Empire V1000 — Tự động đồng bộ & xuất bản toàn cầu lên GitHub Pages (0 đồng)
$ErrorActionPreference = 'Stop'
$root = 'C:\DRHAODUONG_SUPREME\DRHAODUONG_EMPIRE_V1000'
$liveUrl = 'https://duonghao22.github.io/drhaoduong-empire-v1000/'

Set-Location $root

if (Test-Path "$root\04_Cau_Hinh_Mo_Rong\catalog.json") {
    Copy-Item "$root\04_Cau_Hinh_Mo_Rong\catalog.json" "$root\catalog.json" -Force
}

Write-Host "=== [1/3] Kiem duyet drh_guard.py ==="
$targets = @("$root\index.html", "$root\catalog.json")
Get-ChildItem "$root\posts" -Recurse -Filter "index.html" -ErrorAction SilentlyContinue | ForEach-Object {
    $targets += $_.FullName
}
python "$root\07_Nhat_Ky_Tu_Nang_Cap\drh_guard.py" --check @targets
if ($LASTEXITCODE -ne 0) {
    Write-Error "drh_guard.py phat hien loi. Dung day len GitHub."
    exit 1
}

Write-Host "=== [2/3] Dong bo Git & Push len nhanh main ==="
git add -A
$changes = git status --porcelain
if ($changes) {
    $stamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
    git commit -m "auto-publish: DRHAODUONG Empire V1000 sync ($stamp)"
    git push origin main
} else {
    Write-Host "[OK] Khong co thay doi moi de commit."
}

Write-Host "=== [3/3] Kiem tra HTTP 200 Live URL ==="
$ok = $false
for ($i = 1; $i -le 12; $i++) {
    try {
        $resp = Invoke-WebRequest -Uri $liveUrl -UseBasicParsing -TimeoutSec 15 -Method Get
        if ($resp.StatusCode -eq 200) {
            Write-Host "[HTTP 200 OK] $liveUrl"
            $ok = $true
            break
        }
    } catch {
        Write-Host "  Lan $i/12: dang cho GitHub Pages cap nhat..."
    }
    Start-Sleep -Seconds 10
}
if (-not $ok) {
    Write-Warning "Chua nhan duoc HTTP 200 trong thoi gian cho."
}
