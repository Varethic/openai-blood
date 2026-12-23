param(
    [string]$Ref = 'HEAD',
    [string]$InventoryPath,
    [switch]$ShowMissing
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$commit = (git -C $repo rev-parse --verify "$Ref^{commit}").Trim()
if ($LASTEXITCODE -ne 0 -or $commit -notmatch '^[a-f0-9]{40,64}$') { throw 'Unknown commit' }
if ($InventoryPath) {
    $raw = Get-Content -Raw -LiteralPath $InventoryPath
} else {
    $raw = (git -C $repo show "$commit`:docs/DirectTypeBindings.json") -join "`n"
    if ($LASTEXITCODE -ne 0) { throw 'DirectTypeBindings.json is not present in the selected commit' }
}
$inventory = $raw | ConvertFrom-Json
if ($inventory.upstreamCommit -ne '3e432ed070623e8b2ea7e131d06b297ca0d36b73') { throw 'Unexpected upstream pin' }

# Cross-check all indexed reference names, including those without a direct mapping.
$reference = @{}
$matrixLines = @(git -C $repo show "$commit`:docs/Parity.md")
if ($LASTEXITCODE -ne 0) { throw 'Parity.md is not present in the selected commit' }
foreach ($line in $matrixLines) {
    if ($line -match '^\| \[`(openai\.types(?:\.[^`]+)?)`\][^|]*\| (.*?) \|') {
        $module = $Matches[1]
        $typeText = $Matches[2]
        foreach ($match in [regex]::Matches($typeText, '`([^`]+)`')) {
            $name = $module + '.' + $match.Groups[1].Value
            if ($reference.ContainsKey($name)) { throw "Duplicate indexed type: $name" }
            $reference[$name] = $true
        }
    }
}
$seen = @{}
$bindingNames = @{}
foreach ($entry in $inventory.directMappings) {
    if ($seen.ContainsKey($entry.upstream) -or -not $reference.ContainsKey($entry.upstream)) { throw "Invalid or duplicate mapped reference: $($entry.upstream)" }
    if ($entry.binding -notmatch '^[A-Za-z][A-Za-z0-9]+$' -or $bindingNames.ContainsKey($entry.binding)) { throw "Invalid or duplicate binding: $($entry.binding)" }
    $seen[$entry.upstream] = $true
    $bindingNames[$entry.binding] = $true
}
foreach ($name in $inventory.notDirectlyMappedReferences) {
    if ($seen.ContainsKey($name) -or -not $reference.ContainsKey($name)) { throw "Invalid or duplicate non-direct reference: $name" }
    $seen[$name] = $true
}
if ($seen.Count -ne $reference.Count -or $seen.Count -ne $inventory.typeReferenceCount -or $bindingNames.Count -ne $inventory.directBindingCount) { throw 'Type inventory counts differ from the pinned reference matrix' }

# Query only committed source declarations, not the working tree or a remote service.
$decl = @{}
$lines = @(git -C $repo grep -h -E '^pub (struct|enum|type) [A-Za-z]' $commit -- src)
if ($LASTEXITCODE -gt 1) { throw 'Could not inspect committed model declarations' }
foreach ($line in $lines) {
    if ($line -match '^pub (?:struct|enum|type) ([A-Za-z][A-Za-z0-9]*)') { $decl[$Matches[1]] = $true }
}
$missing = @($inventory.directMappings | Where-Object { -not $decl.ContainsKey($_.binding) })
Write-Output "Commit: $commit"
Write-Output "Pinned module-qualified type references: $($reference.Count)"
Write-Output "Audited direct named declarations present: $($inventory.directBindingCount - $missing.Count)/$($inventory.directBindingCount)"
Write-Output "References outside direct mapping: $($inventory.notDirectlyMappedReferences.Count) (may have documented alternate representations)"
foreach ($group in ($inventory.directMappings | Group-Object group | Sort-Object Name)) {
    $groupMissing = @($missing | Where-Object { $_.group -eq $group.Name }).Count
    Write-Output "$($group.Name): $($group.Count - $groupMissing)/$($group.Count)"
}
if ($ShowMissing) { foreach ($entry in $missing) { Write-Output "Missing audited declaration: $($entry.upstream) -> $($entry.binding)" } }
Write-Output 'This validates the audited name/declaration mapping only. It does not compare complete fields, aliases, validation, or SDK behavior.'
if ($missing.Count -gt 0) { exit 1 }