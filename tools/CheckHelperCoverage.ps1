param(
    [string]$Ref = 'HEAD',
    [string]$InventoryPath,
    [switch]$ShowMissing
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$commit = (git -C $repo rev-parse --verify "$Ref^{commit}").Trim()
if ($LASTEXITCODE -ne 0 -or $commit -notmatch '^[0-9a-f]{40,64}$') { throw 'Unknown commit' }
if ($InventoryPath) {
    $raw = Get-Content -Raw -LiteralPath $InventoryPath
} else {
    $raw = (git -C $repo show "$commit`:docs/HelperCoverage.json") -join "`n"
    if ($LASTEXITCODE -ne 0) { throw 'HelperCoverage.json is not present in the selected commit' }
}
$inventory = $raw | ConvertFrom-Json
if ($inventory.upstreamCommit -ne '3e432ed070623e8b2ea7e131d06b297ca0d36b73') { throw 'Unexpected upstream pin' }

# Compare the exact generated helper names to the committed pinned API matrix.
$matrixLines = @(git -C $repo show "$commit`:docs/Parity.md")
if ($LASTEXITCODE -ne 0) { throw 'Parity.md is not present in the selected commit' }
$reference = @{}
foreach ($line in $matrixLines) {
    if ($line -match '^\| \[`(client\.[^`]+)`\]\([^)]*\) \| `([^`]+)` \|') {
        $name = $Matches[1]
        $shape = $Matches[2]
        if ($shape -match '^(get|post|put|patch|delete|head|options) ') { continue }
        if ($reference.ContainsKey($name)) { throw "Duplicate reference helper: $name" }
        $reference[$name] = $true
    }
}
$seen = @{}
$bindings = @{}
foreach ($entry in $inventory.helpers) {
    if ($seen.ContainsKey($entry.operation)) { throw "Duplicate mapped helper: $($entry.operation)" }
    $seen[$entry.operation] = $true
    if (-not $reference.ContainsKey($entry.operation)) { throw "Unexpected helper: $($entry.operation)" }
    if ($entry.binding -notmatch '^[A-Za-z][A-Za-z0-9]+$' -or $entry.source -notmatch '^src/[A-Za-z0-9/]+\.blood$') {
        throw "Invalid binding declaration or source path: $($entry.operation)"
    }
    $bindings[$entry.source + '|' + $entry.binding] = $true
}
if ($seen.Count -ne $reference.Count -or $seen.Count -ne $inventory.pinnedHelperCount -or $bindings.Count -ne $inventory.distinctBindingCount) {
    throw "Helper inventory counts differ: $($seen.Count) mapped; $($reference.Count) reference; $($bindings.Count) distinct bindings"
}

# Inspect committed public function declarations only, without network or authentication.
$symbols = @{}
$declarations = @(git -C $repo grep -n -E '^pub fn [A-Za-z][A-Za-z0-9]*[<(]' $commit -- src)
if ($LASTEXITCODE -gt 1) { throw 'Could not read committed source declarations' }
foreach ($line in $declarations) {
    if ($line -match '^[a-f0-9]+:(src/[^:]+):[0-9]+:pub fn ([A-Za-z][A-Za-z0-9]*)[<(]') {
        $symbols[($Matches[1] + '|' + $Matches[2])] = $true
    }
}
$missing = @()
$present = 0
foreach ($entry in $inventory.helpers) {
    if ($symbols.ContainsKey($entry.source + '|' + $entry.binding)) { $present++ }
    else { $missing += $entry }
}
Write-Output "Commit: $commit"
Write-Output "Pinned generated helpers with committed binding declarations: $present/$($inventory.pinnedHelperCount)"
Write-Output "Distinct helper bindings mapped: $($bindings.Count)"
foreach ($group in ($inventory.helpers | Group-Object group | Sort-Object Name)) {
    $groupMissing = @($missing | Where-Object { $_.group -eq $group.Name }).Count
    Write-Output "$($group.Name): $($group.Count - $groupMissing)/$($group.Count)"
}
if ($ShowMissing) {
    foreach ($entry in $missing) { Write-Output "Missing: $($entry.operation) -> $($entry.source):$($entry.binding)" }
}
Write-Output 'This checks helper bindings only; compile/tests, semantics, and complete Python SDK parity require separate verification.'
if ($missing.Count -gt 0) { exit 1 }