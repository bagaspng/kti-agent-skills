# Installer Unila Academic & Research Skills (Windows PowerShell)
#   .\install.ps1                      -> tanya dulu sebelum menimpa skill yang sudah ada
#   .\install.ps1 -Force               -> timpa tanpa bertanya
#   .\install.ps1 -Only claude,codex   -> pasang hanya ke agen tertentu
#                (pilihan: gemini, agents, claude, codex)
param(
    [switch]$Force,
    [ValidateSet("gemini", "agents", "claude", "codex")][string[]]$Only
)
$ErrorActionPreference = "Stop"

$RepoRoot     = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillsSource = Join-Path $RepoRoot "skills"
$SkillNames   = @("panduan-kti-unila", "riset-dan-sidang-ilmiah")

$Targets = [ordered]@{
    gemini = @(
        (Join-Path $HOME ".gemini\config\skills"),
        (Join-Path $HOME ".gemini\antigravity\skills"),
        (Join-Path $HOME ".gemini\skills")
    )
    agents = @((Join-Path $HOME ".agents\skills"))
    claude = @((Join-Path $HOME ".claude\skills"))
    codex  = @((Join-Path $HOME ".codex\skills"))
}
$Selected = if ($Only) { $Only } else { @("gemini", "agents", "claude", "codex") }

foreach ($agent in $Selected) {
    foreach ($root in $Targets[$agent]) {
        # Tanpa -Only, lewati Codex/Gemini yang tidak terpasang di komputer ini.
        if (-not $Only -and $agent -in @("codex", "gemini") -and -not (Test-Path (Split-Path $root -Parent))) { continue }
        New-Item -ItemType Directory -Force -Path $root | Out-Null
        foreach ($name in $SkillNames) {
            $src = Join-Path $SkillsSource $name
            $dst = Join-Path $root $name
            if (Test-Path $dst) {
                if (-not $Force) {
                    $a = Read-Host "Timpa $dst ? [y/N]"
                    if ($a -notmatch '^(y|ya)$') { Write-Host "[LEWATI] $dst" -ForegroundColor Yellow; continue }
                }
                Remove-Item -Path $dst -Recurse -Force
            }
            Copy-Item -Path $src -Destination $dst -Recurse -Force
            Get-ChildItem $dst -Recurse -Directory -Filter __pycache__ -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force
            Write-Host "[OK] Terpasang: $dst" -ForegroundColor Green
        }
    }
}

Write-Host "`nSelesai. Mulai ulang sesi chat AI Agent Anda agar skill terbaca." -ForegroundColor Cyan
