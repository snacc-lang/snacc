# Every second: the MB that all programs asked for, the most there can be, and who asked for the most.
while ($true) {
    $all = Get-CimInstance Win32_PerfRawData_PerfOS_Memory
    $top = Get-Process | Sort-Object PagedMemorySize64 -Descending | Select-Object -First 5 |
        ForEach-Object { "$($_.ProcessName) $([int]($_.PagedMemorySize64 / 1MB))" }
    "$([int]($all.CommittedBytes / 1MB)) of $([int]($all.CommitLimit / 1MB)) at $(Get-Date -Format HH:mm:ss): $($top -join ', ')"
    Start-Sleep 1
}
