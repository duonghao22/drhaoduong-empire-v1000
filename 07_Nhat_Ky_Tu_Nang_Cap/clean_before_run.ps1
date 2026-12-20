# DRHAODUONG Shuhari OS V1000 — Dọn RAM & tiến trình nền trước phiên 05:00 AM
$ErrorActionPreference = 'Continue'
$root = 'C:\DRHAODUONG_SUPREME\DRHAODUONG_EMPIRE_V1000'

Write-Host "=== [clean_before_run] Giai phong RAM & don tep tam ==="
foreach ($procName in @('Zalo', 'ZaloCall')) {
    $procs = Get-Process -Name $procName -ErrorAction SilentlyContinue
    if ($procs) {
        $procs | Stop-Process -Force -ErrorAction SilentlyContinue
        Write-Host "[OK] Da dong tien trinh nen: $procName ($($procs.Count))"
    } else {
        Write-Host "[INFO] Khong co tien trinh $procName dang chay."
    }
}

$removed = 0
Get-ChildItem -Path $root -Recurse -Filter '*.tmp' -ErrorAction SilentlyContinue | ForEach-Object {
    try {
        Remove-Item $_.FullName -Force -ErrorAction Stop
        $removed++
    } catch {}
}

[System.GC]::Collect()
[System.GC]::WaitForPendingFinalizers()
$os = Get-CimInstance Win32_OperatingSystem
$freeGB = [math]::Round($os.FreePhysicalMemory / 1MB, 2)
Write-Host "[OK] Don $removed tep tam | RAM trong hien tai: $freeGB GB"
