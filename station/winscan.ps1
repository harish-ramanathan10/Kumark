# Kumark: scans through the same Windows scanning service the Windows Scan app uses.
# It works with the scanner drivers Windows installs by itself (USB or Wi-Fi), which the
# older WIA route can't always read from. Kumark runs this; it writes its answer as JSON to -Out.
#   -Action list                       every scanner Windows knows, and whether it has a feeder
#   -Action scan -Pnp ... -Name ...    scans everything in the feeder into -Folder
param(
    [string]$Action = "list",
    [string]$Out = "",
    [string]$Pnp = "none",
    [string]$Name = "none",
    [string]$Folder = "",
    [int]$Duplex = 0,
    [int]$Dpi = 200
)
$ErrorActionPreference = "Stop"

function Save($obj) {
    $json = ConvertTo-Json -InputObject $obj -Depth 4 -Compress
    if ($Out) { [IO.File]::WriteAllText($Out, $json, [Text.Encoding]::UTF8) } else { $json }
}

function Inner($e) {
    $x = $e
    while ($x.InnerException) { $x = $x.InnerException }
    $x
}

try {
    Add-Type -AssemblyName System.Runtime.WindowsRuntime
    $null = [Windows.Devices.Scanners.ImageScanner, Windows.Devices.Scanners, ContentType = WindowsRuntime]
    $null = [Windows.Devices.Enumeration.DeviceInformation, Windows.Devices.Enumeration, ContentType = WindowsRuntime]
    $null = [Windows.Storage.StorageFolder, Windows.Storage, ContentType = WindowsRuntime]
    $ext = [System.WindowsRuntimeSystemExtensions].GetMethods()
    $asTask1 = $ext | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1
    $asTask2 = $ext | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperationWithProgress`2' } | Select-Object -First 1
} catch {
    Save @{ found = $false; error = "This copy of Windows can't scan this way: " + (Inner $_.Exception).Message }
    exit 0
}

function Await($op, [Type]$type) {
    $task = $asTask1.MakeGenericMethod($type).Invoke($null, @($op))
    $null = $task.Wait(-1)
    $task.Result
}

function AwaitProgress($op, [Type]$type, [Type]$progress) {
    $task = $asTask2.MakeGenericMethod($type, $progress).Invoke($null, @($op))
    $null = $task.Wait(-1)
    $task.Result
}

$scannerType = [Windows.Devices.Scanners.ImageScanner]
$feeder = [Windows.Devices.Scanners.ImageScannerScanSource]::Feeder

function Scanners {
    $sel = $scannerType::GetDeviceSelector()
    $found = Await ([Windows.Devices.Enumeration.DeviceInformation]::FindAllAsync($sel)) ([Windows.Devices.Enumeration.DeviceInformationCollection])
    $list = @()
    for ($i = 0; $i -lt $found.Count; $i++) { $list += $found[$i] }
    $list
}

function Open($id) {
    try { Await ($scannerType::FromIdAsync($id)) $scannerType } catch { $script:openError = (Inner $_.Exception).Message; $null }
}

try {
    $all = Scanners
    if ($Action -eq "list") {
        $rows = @()
        foreach ($d in $all) {
            $hasFeeder = $null
            try {
                $s = Await ($scannerType::FromIdAsync($d.Id)) $scannerType
                $hasFeeder = $s.IsScanSourceSupported($feeder)
            } catch { }
            $rows += @{ id = $d.Id; name = $d.Name; enabled = $d.IsEnabled; feeder = $hasFeeder }
        }
        $direct = $null
        if ($Pnp -ne "none") {
            $s = Open $Pnp
            if ($s) { $direct = @{ id = $Pnp; feeder = $s.IsScanSourceSupported($feeder) } }
            else { $direct = @{ id = $Pnp; error = $script:openError } }
        }
        Save @{ found = $true; scanners = $rows; selector = $scannerType::GetDeviceSelector(); direct = $direct }
        exit 0
    }

    # the scanner Kumark asked for: same Windows device path, else same name, else the only one
    $pick = $all | Where-Object { $Pnp -ne "none" -and $_.Id -ieq $Pnp } | Select-Object -First 1
    if (-not $pick) { $pick = $all | Where-Object { $Name -ne "none" -and $_.Name -ieq $Name } | Select-Object -First 1 }
    if (-not $pick -and $all.Count -eq 1) { $pick = $all[0] }
    if ($pick) { $s = Open $pick.Id; $label = $pick.Name }
    elseif ($Pnp -ne "none") { $s = Open $Pnp; $label = $Name }   # not listed, but Windows may still open it by its path
    if (-not $s) { Save @{ found = $false; error = "Windows Scan can't reach this scanner" }; exit 0 }

    if (-not $s.IsScanSourceSupported($feeder)) { Save @{ found = $true; error = "no feeder"; nofeeder = $true }; exit 0 }
    $fc = $s.FeederConfiguration
    try { if ($fc.IsColorModeSupported([Windows.Devices.Scanners.ImageScannerColorMode]::Grayscale)) { $fc.ColorMode = [Windows.Devices.Scanners.ImageScannerColorMode]::Grayscale } } catch { }
    try {
        $r = New-Object Windows.Devices.Scanners.ImageScannerResolution
        $r.DpiX = $Dpi; $r.DpiY = $Dpi
        $fc.DesiredResolution = $r
    } catch { }
    foreach ($f in @("Png", "DeviceIndependentBitmap", "Tiff", "Jpeg")) {
        try {
            $fmt = [Windows.Devices.Scanners.ImageScannerFormat]::$f
            if ($fc.IsFormatSupported($fmt)) { $fc.Format = $fmt; break }
        } catch { }
    }
    try { $fc.Duplex = [bool]($Duplex -and $fc.CanScanDuplex) } catch { }
    try { $fc.MaxNumberOfPages = 0 } catch { }   # 0 = everything in the feeder

    $folderObj = Await ([Windows.Storage.StorageFolder]::GetFolderFromPathAsync($Folder)) ([Windows.Storage.StorageFolder])
    $result = AwaitProgress ($s.ScanFilesToFolderAsync($feeder, $folderObj)) ([Windows.Devices.Scanners.ImageScannerScanResult]) ([UInt32])
    $files = @()
    foreach ($file in $result.ScannedFiles) { $files += $file.Path }
    Save @{ found = $true; files = $files; scanner = $label }
} catch {
    # many drivers end a feeder run with "paper empty" once the last page is through: keep what was scanned
    $x = Inner $_.Exception
    $got = @()
    if ($Folder -and (Test-Path -LiteralPath $Folder)) {
        $got = @(Get-ChildItem -LiteralPath $Folder -File | Sort-Object LastWriteTime | ForEach-Object { $_.FullName })
    }
    Save @{ found = $true; error = $x.Message; hresult = $x.HResult; files = $got }
}
