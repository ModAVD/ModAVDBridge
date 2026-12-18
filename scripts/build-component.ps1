# SPDX-License-Identifier: AGPL-3.0-or-later
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$OutDir,
    [string]$Ndk = $env:ANDROID_NDK_ROOT
)
$ErrorActionPreference = 'Stop'
if (-not $IsWindows) { throw 'The bridge build uses Windows PowerShell 7 and the Windows NDK.' }
if (-not $Ndk) { throw 'Set ANDROID_NDK_ROOT to Android NDK r27c or pass -Ndk.' }
$ndkRoot = (Resolve-Path -LiteralPath $Ndk).Path
$properties = Get-Content -LiteralPath (Join-Path $ndkRoot 'source.properties')
if ($properties -cnotcontains 'Pkg.Revision = 27.2.12479018') {
    throw 'Android NDK r27c (27.2.12479018) is required.'
}
$root = Split-Path -Parent $PSScriptRoot
$destination = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutDir)
if (Test-Path -LiteralPath $destination) { throw 'Use a fresh output directory.' }
New-Item -ItemType Directory -Path $destination | Out-Null
$bridge = Join-Path $root 'bridge/scripts'
$shim = Join-Path $bridge 'build-nbshim.ps1'
$gate = Join-Path $bridge 'build-companion.ps1'
$prefetch = Join-Path $root 'prefetch/scripts/build-prefetch.ps1'

& $shim -Ndk $ndkRoot -OutDir (Join-Path $destination 'classic-nbshim')
& $gate -Ndk $ndkRoot -OutDir (Join-Path $destination 'classic-gate')
& $shim -Ndk $ndkRoot -OutDir (Join-Path $destination 'next-nbshim') -Next
& $gate -Ndk $ndkRoot -OutDir (Join-Path $destination 'next-gate') -Next
& $prefetch -Ndk $ndkRoot -OutDir (Join-Path $destination 'prefetch') -SkipHostTests

$assets = Join-Path $destination 'assets'
New-Item -ItemType Directory -Path $assets | Out-Null
$mapping = [ordered]@{
    'libmodavd_bridge.so' = 'classic-nbshim/libs/x86_64/libmodavd_bridge.so'
    'libmodavd_gate.so' = 'classic-gate/libs/x86_64/libmodavd_gate.so'
    'next-libmodavd_bridge.so' = 'next-nbshim/libs/x86_64/libmodavd_bridge.so'
    'libmodavd_gate_next.so' = 'next-gate/libs/x86_64/libmodavd_gate_next.so'
    'modavd-prefetch' = 'prefetch/modavd-prefetch'
}
foreach ($name in $mapping.Keys) {
    Copy-Item -LiteralPath (Join-Path $destination $mapping[$name]) -Destination (Join-Path $assets $name)
}
Copy-Item -LiteralPath (Join-Path $root 'bridge/nbshim/modavd_bridge.rc') -Destination $assets
