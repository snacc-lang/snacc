# Every second, in MB: what Windows has promised and the most that it can, how much of that programs
# hold together, how many there are, what the kernel holds in its pools, and who holds the most.
while ($true) {
    $all = Get-CimInstance Win32_PerfRawData_PerfOS_Memory
    $programs = Get-Process | Sort-Object PagedMemorySize64 -Descending
    $sum = ($programs | Measure-Object PagedMemorySize64 -Sum).Sum
    $top = $programs | Select-Object -First 4 |
        ForEach-Object { "$($_.ProcessName) $([int]($_.PagedMemorySize64 / 1MB))" }
    "$(Get-Date -Format HH:mm:ss) $([int]($all.CommittedBytes / 1MB)) of $([int]($all.CommitLimit / 1MB))" +
        " programs $([int]($sum / 1MB)) in $($programs.Count)" +
        " pools $([int]($all.PoolNonpagedBytes / 1MB)) $([int]($all.PoolPagedBytes / 1MB))" +
        ": $($top -join ', ')"
    Start-Sleep 1
}
