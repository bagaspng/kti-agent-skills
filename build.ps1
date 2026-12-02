# Bangun artefak turunan dari skills/ (satu-satunya sumber kebenaran).
#   .\build.ps1          -> perbarui .agents/skills dan dist/*.skill
#   .\build.ps1 -Check   -> hanya periksa; keluar dengan kode 1 bila ada yang usang (untuk CI)
param([switch]$Check)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$Root   = Split-Path -Parent $MyInvocation.MyCommand.Path
$Skills = Join-Path $Root "skills"
$Names  = @("panduan-kti-unila", "riset-dan-sidang-ilmiah")

function Get-Files($dir) {
    Get-ChildItem $dir -Recurse -File |
        Where-Object { $_.FullName -notmatch '\\(__pycache__|\.pytest_cache)\\' -and $_.Extension -notin '.pyc' } |
        ForEach-Object { $_.FullName.Substring($dir.Length).TrimStart('\') }
}

$stale = $false
foreach ($n in $Names) {
    $src = Join-Path $Skills $n
    if (-not (Test-Path (Join-Path $src "SKILL.md"))) { throw "SKILL.md tidak ada di $src" }

    # 1. Cermin .agents/skills
    $mirror = Join-Path $Root ".agents\skills\$n"
    $srcFiles = @(Get-Files $src)
    $diff = $false
    if (-not (Test-Path $mirror)) { $diff = $true }
    else {
        $mFiles = @(Get-Files $mirror)
        if (Compare-Object $srcFiles $mFiles) { $diff = $true }
        else { foreach ($f in $srcFiles) {
            if ((Get-FileHash (Join-Path $src $f)).Hash -ne (Get-FileHash (Join-Path $mirror $f)).Hash) { $diff = $true; break } } }
    }
    if ($diff) {
        if ($Check) { Write-Host "[USANG] .agents/skills/$n" -ForegroundColor Yellow; $stale = $true }
        else {
            if (Test-Path $mirror) { Remove-Item $mirror -Recurse -Force }
            New-Item -ItemType Directory -Force -Path (Split-Path $mirror) | Out-Null
            Copy-Item $src $mirror -Recurse -Force
            Get-ChildItem $mirror -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force
            Write-Host "[OK] cermin .agents/skills/$n" -ForegroundColor Green
        }
    }

    # 2. Arsip dist/*.skill (zip dengan jalur relatif '<nama>/...')
    $zipPath = Join-Path $Root "dist\$n.skill"
    $tmp = Join-Path ([IO.Path]::GetTempPath()) "$n-$([guid]::NewGuid().ToString('N')).skill"
    $zip = [IO.Compression.ZipFile]::Open($tmp, 'Create')
    try {
        foreach ($f in ($srcFiles | Sort-Object)) {
            $entry = "$n/" + ($f -replace '\\', '/')
            [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, (Join-Path $src $f), $entry, 'Optimal')
        }
    } finally { $zip.Dispose() }

    $same = $false
    if (Test-Path $zipPath) {
        $a = [IO.Compression.ZipFile]::OpenRead($zipPath); $b = [IO.Compression.ZipFile]::OpenRead($tmp)
        try {
            function Read-Entry($e) { $s = $e.Open(); $m = New-Object IO.MemoryStream; $s.CopyTo($m); $s.Dispose(); ,$m.ToArray() }
            $an = @($a.Entries | Where-Object { $_.Length -gt 0 -or $_.FullName -notmatch '/$' } | ForEach-Object FullName | Sort-Object)
            $bn = @($b.Entries | ForEach-Object FullName | Sort-Object)
            $same = -not (Compare-Object $an $bn)
            if ($same) { foreach ($e in $b.Entries) {
                $x = Read-Entry $a.GetEntry($e.FullName); $y = Read-Entry $e
                if ([Convert]::ToBase64String($x) -ne [Convert]::ToBase64String($y)) { $same = $false; break } } }
        } finally { $a.Dispose(); $b.Dispose() }
    }
    if ($same) { Remove-Item $tmp -Force }
    elseif ($Check) { Remove-Item $tmp -Force; Write-Host "[USANG] dist/$n.skill" -ForegroundColor Yellow; $stale = $true }
    else {
        New-Item -ItemType Directory -Force -Path (Split-Path $zipPath) | Out-Null
        Move-Item $tmp $zipPath -Force
        Write-Host "[OK] dist/$n.skill" -ForegroundColor Green
    }
}

if ($Check -and $stale) { Write-Host "Ada artefak usang. Jalankan .\build.ps1" -ForegroundColor Red; exit 1 }
Write-Host "Selesai." -ForegroundColor Cyan
