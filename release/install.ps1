# Installs snacc @version@: fetches the compiler, checks its hash, and puts it into %LOCALAPPDATA%\snacc.
#   SNACC_DIR   another directory
#   SNACC_FROM  other addresses to fetch from, with spaces between them. The next one is asked when one does not answer
$ErrorActionPreference = "Stop"

$version = "@version@"
$dir = if ($env:SNACC_DIR) { $env:SNACC_DIR } else { Join-Path $env:LOCALAPPDATA "snacc" }
$from = if ($env:SNACC_FROM) { $env:SNACC_FROM } else { "https://github.com/snacc-lang/snacc/releases/download/v$version" }
$name = "snacc-$version-x86_64-windows.exe"

$work = Join-Path ([IO.Path]::GetTempPath()) ([Guid]::NewGuid())
New-Item -ItemType Directory $work | Out-Null
try {
    $client = New-Object Net.WebClient
    $sums = $null
    foreach ($one in $from -split " ") {
        try {
            $client.DownloadFile("$one/$name", "$work\$name")
            $sums = $client.DownloadString("$one/SHA256SUMS") -split "`n"
            break
        } catch { [Console]::Error.WriteLine("install: cannot fetch $name from ${one}: $($_.Exception.Message)") }
    }
    if (-not $sums) { throw "no address has $name" }
    $line = $sums | Where-Object { $_.EndsWith("  $name") }
    if (-not $line) { throw "SHA256SUMS does not list $name" }
    $hash = (Get-FileHash "$work\$name" -Algorithm SHA256).Hash
    if ($hash -ne $line.Split(" ")[0]) { throw "$name does not have the hash in SHA256SUMS" }

    New-Item -ItemType Directory -Force $dir | Out-Null
    # A program that runs right now can be renamed and not written over.
    $old = Join-Path $dir "snacc.old.exe"
    $to = Join-Path $dir "snacc.exe"
    if (Test-Path $old) { Remove-Item $old }
    if (Test-Path $to) { Move-Item $to $old }
    Move-Item "$work\$name" $to
    Write-Output "installed $to"
} finally {
    Remove-Item -Recurse $work
}
if (($env:PATH -split ";") -notcontains $dir) {
    Write-Output "$dir is not in PATH: run this line, and open a new terminal"
    Write-Output "  [Environment]::SetEnvironmentVariable('PATH', '$dir;' + [Environment]::GetEnvironmentVariable('PATH', 'User'), 'User')"
}
