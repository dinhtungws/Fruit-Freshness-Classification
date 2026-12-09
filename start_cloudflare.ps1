# Khởi chạy ứng dụng web và mở link công khai miễn phí qua Cloudflare Tunnel
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$cloudflared = Get-Command cloudflared -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -First 1
if (-not $cloudflared) {
    foreach ($candidate in @(
        "C:\Program Files (x86)\cloudflared\cloudflared.exe",
        "C:\Program Files\cloudflared\cloudflared.exe"
    )) {
        if (Test-Path $candidate) {
            $cloudflared = $candidate
            break
        }
    }
}

if (-not $cloudflared) {
    Write-Error "Chưa tìm thấy cloudflared. Hãy cài bằng: winget install -e --id Cloudflare.cloudflared"
}

$pyProc = $null
$listening = Get-NetTCPConnection -LocalPort 7860 -State Listen -ErrorAction SilentlyContinue

try {
    if (-not $listening) {
        Write-Host "Đang khởi động app.py trên cổng 7860..." -ForegroundColor Green
        $pyProc = Start-Process -FilePath ".\venv\Scripts\python.exe" -ArgumentList "-u", "app.py" -NoNewWindow -PassThru
        for ($i = 0; $i -lt 45; $i++) {
            if ($pyProc.HasExited) {
                throw "app.py dừng sớm với mã lỗi $($pyProc.ExitCode)."
            }
            try {
                $resp = Invoke-WebRequest -Uri "http://127.0.0.1:7860" -UseBasicParsing -TimeoutSec 2
                if ($resp.StatusCode -eq 200) { break }
            } catch {
                Start-Sleep -Seconds 1
            }
        }
    } else {
        Write-Host "app.py đã chạy sẵn trên cổng 7860." -ForegroundColor Yellow
    }

    Write-Host "Đang mở Cloudflare Tunnel (link https://...trycloudflare.com sẽ hiện bên dưới)..." -ForegroundColor Cyan
    & $cloudflared tunnel --url http://127.0.0.1:7860
}
finally {
    if ($pyProc -and -not $pyProc.HasExited) {
        Write-Host "Đang dừng app.py..." -ForegroundColor Yellow
        Stop-Process -Id $pyProc.Id -Force -ErrorAction SilentlyContinue
    }
}
