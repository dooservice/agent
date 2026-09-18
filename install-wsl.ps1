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
function Fail  ($text) { Write-Host "`nERROR: $text`n" -ForegroundColor Red; exit 1 }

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

# Whatever Ubuntu is already here is the one used. Installing a second distribution
# beside the one somebody already works in would leave two Ubuntus on the machine, one
# of them with their files and the other with their server.
$distros = @((wsl.exe --list --quiet) -replace "`0", "" -split "`r?`n" |
             ForEach-Object { $_.Trim() } | Where-Object { $_ })
$ubuntus = @($distros | Where-Object { $_ -like "Ubuntu*" } | Sort-Object -Descending)

if ($ubuntus.Count -eq 0) {
    Info "No Ubuntu here yet - installing $Preferred"
    wsl.exe --install -d $Preferred
    Fail "Open Ubuntu once to create your user, then run this command again."
}

$Distro = $ubuntus[0]
$release = (wsl.exe -d $Distro -u root -- bash -lc ". /etc/os-release && echo `$VERSION_ID" 2>$null).Trim()
Good "Using $Distro (Ubuntu $release)"

if ($release -and $release -notin @("22.04", "24.04")) {
    Info "Ubuntu $release is not one of the tested releases (22.04, 24.04) - it may still work"
}

# -- 3 - Mirrored networking --------------------------------------------------
Step "Network"

# Without this the server answers on an address of its own inside a NAT, and the name
# the platform publishes -the one this machine has on the network- reaches Windows and
# stops there. Mirrored networking gives the virtual machine the host's own interfaces.
$configPath = Join-Path $env:USERPROFILE ".wslconfig"
$config = if (Test-Path $configPath) { Get-Content $configPath -Raw } else { "" }

if ($config -match "networkingMode\s*=\s*mirrored") {
    Good "Already mirrored"
} else {
    if ($config -notmatch "\[wsl2\]") { $config = "[wsl2]`r`n" + $config }
    $config = $config -replace "(?m)^\s*networkingMode\s*=.*$", ""
    $config = $config -replace "\[wsl2\]", "[wsl2]`r`nnetworkingMode=mirrored"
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

# -- 4 - The agent, inside Ubuntu ---------------------------------------------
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
