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
    $raw = (git -C $repo show "$commit`:docs/OperationCoverage.json") -join "`n"
    if ($LASTEXITCODE -ne 0) { throw 'OperationCoverage.json is not present in the selected commit' }
}
$inventory = $raw | ConvertFrom-Json
if ($inventory.upstreamCommit -ne '3e432ed070623e8b2ea7e131d06b297ca0d36b73') { throw 'Unexpected upstream pin' }

# Check the inventory against every pinned HTTP row in the committed parity matrix.
$matrixLines = @(git -C $repo show "$commit`:docs/Parity.md")
if ($LASTEXITCODE -ne 0) { throw 'Parity.md is not present in the selected commit' }
$reference = @{}
foreach ($line in $matrixLines) {
    if ($line -match '^\| \[`(client\.[^`]+)`\]\([^)]*\) \| `(get|post|put|patch|delete|head|options) ([^`]+)` \|') {
        $name = $Matches[1]
        if ($reference.ContainsKey($name)) { throw "Duplicate reference operation: $name" }
        $reference[$name] = $Matches[2].ToUpperInvariant() + ' ' + $Matches[3]
    }
}
$seen = @{}
$routes = @{}
foreach ($entry in $inventory.operations) {
    if ($seen.ContainsKey($entry.operation)) { throw "Duplicate mapped operation: $($entry.operation)" }
    $seen[$entry.operation] = $true
    $route = $entry.method + ' ' + $entry.path
    $routes[$route] = $true
    if (-not $reference.ContainsKey($entry.operation) -or $reference[$entry.operation] -cne $route) {
        throw "Reference method/path mismatch: $($entry.operation)"
    }
    if ($entry.binding -notmatch '^[A-Za-z][A-Za-z0-9]+$' -or $entry.source -notmatch '^src/[A-Za-z0-9/]+\.blood$') {
        throw "Invalid binding declaration or source path: $($entry.operation)"
    }
}
if ($seen.Count -ne $reference.Count -or $seen.Count -ne $inventory.pinnedOperationCount -or $routes.Count -ne $inventory.distinctMethodPathCount) {
    throw "Inventory/reference counts differ: $($seen.Count) mapped; $($reference.Count) reference; $($routes.Count) routes"
}

# Query only committed source; no checkout changes, remote access, credentials or API calls.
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
foreach ($entry in $inventory.operations) {
    if ($symbols.ContainsKey($entry.source + '|' + $entry.binding)) { $present++ }
    else { $missing += $entry }
}
$additional = @($inventory.additionalDeprecatedOperations | Where-Object { $symbols.ContainsKey($_.source + '|' + $_.binding) }).Count
Write-Output "Commit: $commit"
Write-Output "Pinned methods with committed binding declarations: $present/$($inventory.pinnedOperationCount)"
Write-Output "Distinct pinned method/path pairs: $($routes.Count)"
Write-Output "Additional deprecated bindings present: $additional/$($inventory.additionalDeprecatedOperations.Count)"
foreach ($group in ($inventory.operations | Group-Object group | Sort-Object Name)) {
    $groupMissing = @($missing | Where-Object { $_.group -eq $group.Name }).Count
    Write-Output "$($group.Name): $($group.Count - $groupMissing)/$($group.Count)"
}
if ($ShowMissing) {
    foreach ($entry in $missing) { Write-Output "Missing: $($entry.operation) -> $($entry.source):$($entry.binding)" }
}
Write-Output 'This checks names and declared source bindings only; compile/tests and full SDK/API behavior require separate verification.'
if ($missing.Count -gt 0) { exit 1 }