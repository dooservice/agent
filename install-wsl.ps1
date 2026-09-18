#Requires -RunAsAdministrator
<#
    dooservice agent installer for Windows, through WSL.

    From the dashboard, one line in PowerShell as administrator:

        $env:DOOSERVICE_TOKEN="<token>"; $env:DOOSERVICE_ORCHESTRATOR="https://api.dooservice.sh"
        irm https://get.dooservice.sh/install-wsl.ps1 | iex

    Windows is the half of this that Linux cannot do for itself. WSL runs in a virtual
    machine behind a NAT, so anything listening inside it is invisible to the rest of
    the network -and to the very address the platform publishes for this server- until
    Windows is told otherwise. This script is that telling: it makes sure WSL is there
    with Ubuntu, switches it to mirrored networking so the machine keeps its own
    address on the network, and then runs the Linux installer inside.
#>

$ErrorActionPreference = "Stop"

$Token        = $env:DOOSERVICE_TOKEN
$Orchestrator = if ($env:DOOSERVICE_ORCHESTRATOR) { $env:DOOSERVICE_ORCHESTRATOR } else { "https://api.dooservice.sh" }
$Nats         = if ($env:DOOSERVICE_NATS) { $env:DOOSERVICE_NATS } else { "nats://nats.dooservice.sh:4222" }
$Preferred    = "Ubuntu-24.04"
$Distro       = $Preferred

function Step  ($text) { Write-Host "`n-- $text --" -ForegroundColor White }
function Info  ($text) { Write-Host "  -> $text" -ForegroundColor Cyan }
function Good  ($text) { Write-Host "  OK  $text" -ForegroundColor Green }
# Stops the script without taking the window with it. This runs through `iex`, inside
# somebody's own PowerShell session, so `exit` closes their console - and with it the
# message that said what went wrong, which is the one thing they needed to read.
function Fail  ($text) {
    Write-Host "`nERROR: $text`n" -ForegroundColor Red
    throw "dooservice: setup stopped"
}

# wsl.exe answers its listings in UTF-16, and PowerShell reads whatever the console
# says it is - which is not that. Read as ANSI, every name comes back with a null
# between each letter and matches nothing, so a machine with Ubuntu on it looks empty
# and gets offered a second one. The encoding is set around the call and put back.
function WslList ($arguments) {
    $previous = [Console]::OutputEncoding
    try {
        [Console]::OutputEncoding = [System.Text.Encoding]::Unicode
        return @(& wsl.exe @arguments 2>$null | ForEach-Object { $_.Trim() } | Where-Object { $_ })
    } finally {
        [Console]::OutputEncoding = $previous
    }
}

if (-not $Token) {
    Fail "No token given. Copy the whole command from the dashboard, which carries it."
}

# -- 1 - Windows is new enough ------------------------------------------------
Step "Checking this machine"

$build = [int](Get-CimInstance Win32_OperatingSystem).BuildNumber
if ($build -lt 22000) {
    Fail @"
This needs Windows 11 (build 22000 or later); this one is $build.

Mirrored networking, which is what lets the instances on this server be reached,
only exists there. On Windows 10 the way to run dooservice is a Linux virtual
machine with a bridged adapter, or a separate machine with Ubuntu.
"@
}
Good "Windows build $build"

# -- 2 - WSL with Ubuntu ------------------------------------------------------
Step "WSL"

if (-not (Get-Command wsl.exe -ErrorAction SilentlyContinue)) {
    Info "Installing WSL with $Preferred - Windows will ask to restart when it finishes"
    wsl.exe --install -d $Preferred
    Fail "Restart Windows, open Ubuntu once to create your user, and run this command again."
}

try { wsl.exe --update | Out-Null } catch { }

# Nothing that is already on this machine is touched: no distribution is removed,
# renamed or replaced. Somebody's WSL holds their work, and a server is never worth
# that.
#
# What each Ubuntu here is, asked of each one: 24.04 or newer is the requirement,
# because the agent is a single binary built on 24.04 and an older release carries
# older system libraries than the ones it was linked against - it does not start.
$distros = @(WslList @("--list", "--quiet"))
$found = @()
foreach ($candidate in $distros | Where-Object { $_ -like "Ubuntu*" }) {
    try {
        $version = (wsl.exe -d $candidate -u root -- bash -lc ". /etc/os-release && echo `$VERSION_ID" 2>$null | Out-String).Trim()
    } catch {
        continue
    }
    if ($version -match '^\d+\.\d+$') {
        $found += [pscustomobject]@{
            Name    = $candidate
            Version = $version
            Number  = [int]($version -replace '\.', '')
        }
    } else {
        # It is here and it did not answer - a distribution that has never been opened
        # answers nothing. Offered anyway, with the truth beside it: the installer
        # inside refuses an Ubuntu that is too old, so nothing is risked by trying.
        $found += [pscustomobject]@{ Name = $candidate; Version = "version unknown"; Number = 2404 }
    }
}

$usable = @($found | Where-Object { $_.Number -ge 2404 } | Sort-Object Number -Descending)
$tooOld = @($found | Where-Object { $_.Number -lt 2404 })

foreach ($old in $tooOld) {
    Info "$($old.Name) is Ubuntu $($old.Version), too old for the agent - leaving it alone"
}

# The distributions this machine could install and does not have. Offered beside the
# ones already here, because a separate Ubuntu is a fair thing to want: the server
# then lives away from the work, and trying it out costs nothing that is already
# there.
$available = @()
try {
    $available = @(WslList @("--list", "--online") |
                   ForEach-Object { ($_ -split '\s{2,}')[0].Trim() } |
                   Where-Object { $_ -like "Ubuntu*" -and $distros -notcontains $_ -and $_ -notmatch "1[0-9]\.|2[0-3]\." })
} catch { }

$options = @()
foreach ($one in $usable) {
    $what = if ($one.Version -eq "version unknown") { "version unknown" } else { "Ubuntu $($one.Version)" }
    $options += [pscustomobject]@{ Name = $one.Name; Label = "$($one.Name) - $what, already installed"; Fresh = $false }
}
foreach ($one in $available) { $options += [pscustomobject]@{ Name = $one;      Label = "$one - install a new one";                                Fresh = $true  } }

if ($options.Count -eq 0) {
    Info "No Ubuntu here that the agent can run on - installing $Preferred"
    $options = @([pscustomobject]@{ Name = $Preferred; Label = $Preferred; Fresh = $true })
}

# Asked, not guessed: each distribution is a separate machine as far as this is
# concerned, with its own files, its own Docker and its own server. Which one this
# runs in is not something to decide on somebody's behalf.
$choice = $options[0]
if ($env:DOOSERVICE_DISTRO) {
    $choice = $options | Where-Object { $_.Name -eq $env:DOOSERVICE_DISTRO } | Select-Object -First 1
    if (-not $choice) { Fail "There is no Ubuntu called $env:DOOSERVICE_DISTRO on this machine." }
} elseif ($options.Count -gt 1) {
    Write-Host ""
    Write-Host "  Which Ubuntu should this server run in?" -ForegroundColor White
    for ($i = 0; $i -lt $options.Count; $i++) {
        Write-Host ("    [{0}] {1}" -f ($i + 1), $options[$i].Label)
    }
    Write-Host ""
    $answer = Read-Host "  Number"
    $index = 0
    if (-not [int]::TryParse($answer, [ref]$index) -or $index -lt 1 -or $index -gt $options.Count) {
        Fail "Pick one of the numbers on the list and run the command again."
    }
    $choice = $options[$index - 1]
}

$Distro = $choice.Name

if ($choice.Fresh) {
    Info "Installing $Distro - nothing you already have is removed or changed"
    wsl.exe --install -d $Distro --no-launch
    if ($LASTEXITCODE -ne 0) {
        wsl.exe --install -d $Distro
        Fail "Open $Distro once to create your user, then run this command again."
    }
}

Good "Using $Distro"

# -- 3 - Mirrored networking --------------------------------------------------
Step "Network"

# Without this the server answers on an address of its own inside a NAT, and the name
# the platform publishes -the one this machine has on the network- reaches Windows and
# stops there. Mirrored networking gives the virtual machine the host's own interfaces.
#
# hostAddressLoopback is the second half, and the one nobody expects to need: without it
# every other computer on the network reaches the instances and this one does not. The
# request never leaves the machine, so Windows hands it to itself instead of to Ubuntu,
# and the person who installed the server is the only person who cannot open it.
$configPath = Join-Path $env:USERPROFILE ".wslconfig"
$config = if (Test-Path $configPath) { Get-Content $configPath -Raw } else { "" }
$mirrored = $config -match "networkingMode\s*=\s*mirrored"
$loopback = $config -match "hostAddressLoopback\s*=\s*true"

if ($mirrored -and $loopback) {
    Good "Already mirrored"
} else {
    if (-not $mirrored) {
        if ($config -notmatch "\[wsl2\]") { $config = "[wsl2]`r`n" + $config }
        $config = $config -replace "(?m)^\s*networkingMode\s*=.*$", ""
        $config = $config -replace "\[wsl2\]", "[wsl2]`r`nnetworkingMode=mirrored"
    }
    if (-not $loopback) {
        $config = $config -replace "(?m)^\s*hostAddressLoopback\s*=.*$", ""
        if ($config -notmatch "\[experimental\]") { $config = $config.TrimEnd() + "`r`n`r`n[experimental]" }
        $config = $config -replace "\[experimental\]", "[experimental]`r`nhostAddressLoopback=true"
    }
    Set-Content -Path $configPath -Value $config.TrimEnd() -Encoding UTF8
    Info "Wrote $configPath"
    Info "Restarting WSL so it takes effect"
    wsl.exe --shutdown
    Start-Sleep -Seconds 3
    Good "Mirrored networking on"
}

# The Hyper-V firewall drops inbound traffic to the virtual machine by default on some
# builds, which would leave the instances reachable from this computer and from nowhere
# else on the network.
try {
    Set-NetFirewallHyperVVMSetting -Name '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}' -DefaultInboundAction Allow -ErrorAction Stop
    Good "Inbound traffic to WSL allowed"
} catch {
    Info "Could not change the Hyper-V firewall - if other computers cannot reach this server, that is where to look"
}

# Windows' own firewall is the other half, and the one that actually drops the traffic:
# with mirrored networking a request to this computer's address is filtered here before
# it ever reaches Ubuntu, and Windows blocks every inbound port nobody asked for. Scoped
# to the local network on purpose - this is a server for the office, not for an airport.
foreach ($rule in @(
    @{ Name = "dooservice-http";  Display = "dooservice HTTP";  Port = 80  },
    @{ Name = "dooservice-https"; Display = "dooservice HTTPS"; Port = 443 }
)) {
    try {
        Remove-NetFirewallRule -Name $rule.Name -ErrorAction SilentlyContinue
        New-NetFirewallRule -Name $rule.Name -DisplayName $rule.Display -Direction Inbound `
            -Protocol TCP -LocalPort $rule.Port -RemoteAddress LocalSubnet -Action Allow `
            -ErrorAction Stop | Out-Null
    } catch {
        Info "Could not open port $($rule.Port) in the Windows firewall - other computers will not reach this server"
    }
}
Good "Ports 80 and 443 open to the local network"

# -- 4 - Ports 80 and 443 ------------------------------------------------------
Step "Ports"

# With mirrored networking, Windows' ports are the server's ports: whatever answers on
# 80 or 443 here is what stops Traefik from starting inside. Better said now, by name,
# than as a failure from Docker eight steps later.
$taken = @()
foreach ($port in 80, 443) {
    $holders = @()
    try {
        $holders = @(Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction Stop)
    } catch {
        continue
    }
    foreach ($holder in $holders) {
        $owner = try { (Get-Process -Id $holder.OwningProcess -ErrorAction Stop).ProcessName } catch { "PID $($holder.OwningProcess)" }
        $taken += "$port is held by $owner"
    }
}

if ($taken.Count -gt 0) {
    Fail @"
$($taken -join "`n")

This server answers on 80 and 443, and cannot share them. What usually holds them on
Windows is IIS or the World Wide Web Publishing service:

    Stop-Service W3SVC -Force
    Set-Service W3SVC -StartupType Disabled

If it is something else, stop it and run this command again. Nothing installed so far
is undone by stopping here.
"@
}
Good "80 and 443 are free"

# -- 5 - The agent, inside Ubuntu ---------------------------------------------
Step "Agent"

$name = $env:COMPUTERNAME.ToLower()
$script = "curl -fsSL https://get.dooservice.sh/install.sh | bash -s -- " +
          "--token '$Token' --orchestrator '$Orchestrator' --nats '$Nats' --name '$name' --private"

wsl.exe -d $Distro -u root -- bash -lc $script
if ($LASTEXITCODE -ne 0) {
    Fail "The installer inside Ubuntu did not finish. Its own message above says why."
}

Good "This computer is now a dooservice server"
Write-Host ""
Write-Host "  It appears in the dashboard as $name, on a private network." -ForegroundColor White
Write-Host "  Give it a domain there, and the instances you create on it will answer" -ForegroundColor White
Write-Host "  under that name from any computer on this network." -ForegroundColor White
Write-Host ""
