# Windows PowerShell 5.1+. Launch in a normal user session, not as Administrator.
[CmdletBinding()]
param(
    [switch]$DryRun,
    [ValidateSet('Both', 'Codex', 'Claude')][string]$Target = 'Both',
    [string]$EarshotSource,
    [switch]$NoEarshotListen,
    [string]$SkillRoot
)
$ErrorActionPreference = 'Stop'
$steps = 'Source', 'Python', 'Venv', 'Packages', 'FFmpeg', 'Earshot', 'Doctor', 'Registration'
$plans = @(
    'Verify complete skill source.',
    'Find Python 3.10+ or install Python.Python.3.12 with winget.',
    'Create or reuse skill-local .venv.',
    'Install and verify CLI and dependencies with pip.',
    'Find ffmpeg and ffprobe or install Gyan.FFmpeg with winget.',
    'Reuse or try to install optional earshot.',
    'Run skill-local vas doctor.',
    "Register and verify ($Target)."
)
function Write-Step([string]$Status, [int]$Number, [string]$Detail) {
    Write-Output ('{0} {1:00} {2}: {3}' -f $Status, $Number, $steps[$Number - 1], $Detail)
}
function Install-Winget([string]$Package, [string]$Scope) {
    $flags = @('install', '--id', $Package, '--exact', '--source', 'winget', '--disable-interactivity')
    if ($Scope) { $flags += @('--scope', $Scope) }
    if ($DryRun) { return ('winget ' + ($flags -join ' ')) }
    $winget = App 'winget.exe'
    if (-not $winget) { return $false }
    return (Invoke-Check $winget $flags)
}
if ($DryRun) {
    $plans[1] = 'If Python is missing: ' + (Install-Winget 'Python.Python.3.12' 'user')
    $plans[4] = 'If FFmpeg is missing: ' + (Install-Winget 'Gyan.FFmpeg' '')
    $plans[5] = 'Try optional listen if space and network allow (estimated 0.5-1.5 GB).'
    if ($NoEarshotListen) { $plans[5] = 'Optional earshot base only; listen disabled.' }
    for ($i = 1; $i -le $steps.Count; $i++) {
        Write-Step 'SKIP' $i ('(dry-run) ' + $plans[$i - 1])
    }
    exit 0
}
function Invoke-Check([string]$Exe, [string[]]$Arguments) {
    # Windows PowerShell 5.1 may wrap native stderr in an ErrorRecord.
    $ErrorActionPreference = 'Continue'
    $global:LASTEXITCODE = 1
    & $Exe @Arguments *>> $log
    return ($global:LASTEXITCODE -eq 0)
}
function App([string]$Name) {
    $cmd = Get-Command $Name -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if ($cmd) { return $cmd.Source }
}
function Refresh-Path {
    $machine = [Environment]::GetEnvironmentVariable('Path', 'Machine')
    $user = [Environment]::GetEnvironmentVariable('Path', 'User')
    $links = Join-Path $env:LOCALAPPDATA 'Microsoft\WinGet\Links'
    $env:Path = (("$env:Path;$machine;$user;$links" -split ';') |
        Where-Object { $_ } | Select-Object -Unique) -join ';'
}
$version = 'import sys; sys.exit(sys.version_info < (3, 10))'
function Find-Python {
    $py = App 'py.exe'
    if ($py -and (Invoke-Check $py @('-3', '-c', $version))) {
        return @{ Path = $py; Prefix = @('-3') }
    }
    $candidates = @(Get-Command python.exe, python3.exe -CommandType Application -All -ErrorAction SilentlyContinue |
        ForEach-Object { $_.Source })
    $candidates += (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe')
    foreach ($candidate in $candidates) {
        if ($candidate -notlike '*\Microsoft\WindowsApps\*' -and
            (Test-Path -LiteralPath $candidate -PathType Leaf) -and
            (Invoke-Check $candidate @('-c', $version))) {
            return @{ Path = $candidate; Prefix = @() }
        }
    }
}
function Test-FFmpeg {
    $mpeg = App 'ffmpeg.exe'
    $probe = App 'ffprobe.exe'
    return ($mpeg -and $probe -and
        (Invoke-Check $mpeg @('-version')) -and (Invoke-Check $probe @('-version')))
}

$step = 1
$log = $null
try {
    $fix = 'Fetch the complete authorized repository; check temporary-directory permission.'
    if (-not $SkillRoot) {
        if (-not $PSScriptRoot) { throw 'Specify -SkillRoot for a scriptblock.' }
        $SkillRoot = Join-Path $PSScriptRoot '..'
    }
    $source = (Get-Item -LiteralPath $SkillRoot).FullName
    foreach ($name in @('SKILL.md','INSTALL.md','README.md','pyproject.toml','requirements.txt',
        'scripts/vas.py','scripts/vas_audio.py','scripts/vas_media.py')) {
        if (-not (Test-Path -LiteralPath (Join-Path $source $name) -PathType Leaf)) { throw "Missing $name" }
    }
    $log = (New-TemporaryFile).FullName
    Write-Step OK $step 'Skill source verified.'

    $step = 2
    $fix = 'Check App Installer (winget) and Python 3.10+; review any package-manager or OS approval prompt.'
    $venv = Join-Path $source '.venv'
    $bin = Join-Path $venv 'Scripts'
    $vp = Join-Path $bin 'python.exe'
    $python = $null
    if (-not (Test-Path -LiteralPath $vp -PathType Leaf) -or -not (Invoke-Check $vp @('-c', $version))) {
        $python = Find-Python
        if (-not $python) {
            $null = Install-Winget 'Python.Python.3.12' 'user'
            Refresh-Path
            $python = Find-Python
        }
        if (-not $python) { throw 'Python 3.10+ unavailable' }
    }
    Write-Step OK $step 'Python 3.10+ available.'

    $step = 3
    $fix = 'Check folder permission and venv/ensurepip; preserve any unrelated path occupying .venv.'
    $entry = Get-Item -LiteralPath $venv -Force -ErrorAction SilentlyContinue
    if ($entry -and ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw '.venv must not be a link'
    }
    $checkVenv = 'import sys; sys.exit(sys.version_info < (3, 10) or sys.prefix == sys.base_prefix)'
    if ((Test-Path -LiteralPath $vp -PathType Leaf) -and (Invoke-Check $vp @('-c', $checkVenv)) -and
        (Invoke-Check $vp @('-m', 'pip', '--version'))) {
        Write-Step SKIP $step 'Reusing skill-local .venv.'
    } else {
        if ($entry -and -not (Test-Path -LiteralPath (Join-Path $venv 'pyvenv.cfg') -PathType Leaf)) {
            throw 'Conflicting .venv path'
        }
        if (-not $python) { $python = Find-Python }
        if (-not $python -or -not (Invoke-Check $python.Path ($python.Prefix + @('-m', 'venv', $venv))) -or
            -not (Invoke-Check $vp @('-c', $checkVenv)) -or -not (Invoke-Check $vp @('-m', 'pip', '--version'))) {
            throw 'Cannot create or repair venv'
        }
        Write-Step OK $step 'Skill-local .venv ready.'
    }
    $env:Path = "$bin;$env:Path"

    $step = 4
    $fix = 'Check package-index access and Python wheel availability.'
    $vas = Join-Path $bin 'vas.exe'
    function Test-Packages {
        return ((Test-Path -LiteralPath $vas -PathType Leaf) -and (Invoke-Check $vas @('--help')) -and
            (Invoke-Check $vp @('-c', 'import yt_dlp, faster_whisper, PIL')) -and
            (Invoke-Check $vp @('-m', 'pip', 'check')))
    }
    $stamp = Join-Path $venv '.vas-install-source'
    $hashes = foreach ($name in @('pyproject.toml','requirements.txt','README.md',
        'scripts/vas.py','scripts/vas_audio.py','scripts/vas_media.py')) {
        (Get-FileHash -LiteralPath (Join-Path $source $name) -Algorithm SHA256).Hash
    }
    $fingerprint = $hashes -join ':'
    if ((Test-Path -LiteralPath $stamp -PathType Leaf) -and
        (Get-Content -LiteralPath $stamp -Raw).Trim() -eq $fingerprint -and (Test-Packages)) {
        Write-Step SKIP $step 'Installed CLI and dependencies are current.'
    } else {
        if (-not (Invoke-Check $vp @('-m','pip','install','--disable-pip-version-check',$source)) -or
            -not (Test-Packages)) { throw 'Package checks failed' }
        Set-Content -LiteralPath $stamp -Value $fingerprint -Encoding ASCII
        Write-Step OK $step 'CLI installed and dependencies verified.'
    }

    $step = 5
    $fix = 'Check winget output and verify that ffmpeg and ffprobe are on PATH.'
    Refresh-Path
    if (Test-FFmpeg) {
        Write-Step SKIP $step 'ffmpeg and ffprobe already work.'
    } else {
        $null = Install-Winget 'Gyan.FFmpeg' ''
        Refresh-Path
        if (-not (Test-FFmpeg)) { throw 'FFmpeg tools unavailable' }
        Write-Step OK $step 'ffmpeg and ffprobe version checks passed.'
    }

    $step = 6
    function Test-Earshot {
        Invoke-Check $vp @('-c', 'from vas_audio import earshot_command; raise SystemExit(not earshot_command())')
    }
    function Test-Listen {
        Invoke-Check $vp @('-c', 'import earshot, torch, transformers, librosa')
    }
    $spec = $null
    if ($EarshotSource) {
        if (Test-Path -LiteralPath $EarshotSource -PathType Container) {
            $spec = (Get-Item -LiteralPath $EarshotSource).FullName
        }
    } elseif (App 'git.exe') {
        $spec = 'earshot @ git+https://github.com/Leonxlnx/earshot'
    }
    $oldPrompt = $env:GIT_TERMINAL_PROMPT
    $detail = 'listen not installed'
    try {
        $env:GIT_TERMINAL_PROMPT = '0'
        $pipInstall = @('-m','pip','install','--retries','1','--timeout','10')
        if (-not $NoEarshotListen -and -not (Test-Listen)) {
            $space = 'import shutil,sys,tempfile; sys.exit(min(shutil.disk_usage(sys.prefix).free, shutil.disk_usage(tempfile.gettempdir()).free) < 4 * 1024**3)'
            if ($spec -and (Invoke-Check $vp @('-c', $space))) {
                Write-Host 'Listen download estimate: 0.5-1.5 GB of wheels; first-use models are separate.'
                if (Invoke-Check $vp ($pipInstall + @('--index-url','https://download.pytorch.org/whl/cpu','torch>=2.6'))) {
                    $extra = if ($EarshotSource) { $spec + '[listen]' } else {
                        'earshot[listen] @ git+https://github.com/Leonxlnx/earshot'
                    }
                    $null = Invoke-Check $vp ($pipInstall + @($extra))
                }
            } else { $detail = 'listen needs 4 GiB free and an earshot source' }
        }
        if (-not (Test-Earshot) -and $spec) { $null = Invoke-Check $vp ($pipInstall + @($spec)) }
        if (Test-Listen) { Write-Step OK $step 'Earshot timeline dependencies available.' }
        elseif (Test-Earshot) { Write-Step SKIP $step "Earshot base only: $detail. See $log." }
        else { Write-Step SKIP $step "Earshot unavailable: $detail. See $log." }
    } finally { $env:GIT_TERMINAL_PROMPT = $oldPrompt }

    $step = 7
    $fix = 'Fix the required dependency reported by vas doctor and rerun.'
    if (-not (Invoke-Check $vas @('doctor'))) { throw 'Doctor failed' }
    Write-Step OK $step 'vas doctor passed.'

    $step = 8
    $fix = 'Check permissions and preserve any different installation at the discovery path.'
    $dests = @()
    if ($Target -in @('Both','Codex')) { $dests += (Join-Path $HOME '.agents\skills\video-analysis-skill') }
    if ($Target -in @('Both','Claude')) { $dests += (Join-Path $HOME '.claude\skills\video-analysis-skill') }
    foreach ($dest in $dests) {
        if ($dest.TrimEnd('\') -ne $source.TrimEnd('\')) {
            $null = New-Item -ItemType Directory -Path (Split-Path -Parent $dest) -Force
            $entry = Get-Item -LiteralPath $dest -Force -ErrorAction SilentlyContinue
            if (-not $entry) {
                $null = New-Item -ItemType Junction -Path $dest -Target $source
                $entry = Get-Item -LiteralPath $dest -Force
            }
            $current = [string](@($entry.Target)[0])
            if ($entry.LinkType -notin @('Junction','SymbolicLink') -or
                $current.TrimEnd('\') -ne $source.TrimEnd('\')) { throw "Destination points elsewhere: $dest" }
        }
        $skill = Join-Path $dest 'SKILL.md'
        if (-not (Test-Path -LiteralPath $skill -PathType Leaf) -or
            -not (Select-String -LiteralPath $skill -Pattern '^name:\s*video-analysis-skill\s*$' -Quiet)) {
            throw "Invalid skill manifest: $skill"
        }
    }
    Write-Step OK $step "Verified discovery entries ($Target); CLI: $vas"
} catch {
    $detail = "$fix $($_.Exception.Message -replace '[\r\n]+', ' ')"
    if ($log) { $detail += " See $log." }
    Write-Step FAIL $step $detail
    exit 1
}
exit 0
