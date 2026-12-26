# Hogwarts 1:1 — Zero-Dependency Native Windows Mini-Launcher & GitHub Auto-Updater
# Requires ONLY built-in Windows 10/11 PowerShell 5.1 + .NET (NO Python needed!).
# Connects directly over HTTPS (TLS 1.2) to public repo Ryslan1209/hogwarts-1to1-mc.

param(
    [switch]$CheckOnly,
    [switch]$DryRun,
    [switch]$TestGui,
    [switch]$TestDownloadCore,
    [switch]$TestLaunch,
    [switch]$PlayNow
)

$ErrorActionPreference = "Stop"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.Windows.Forms.Application]::EnableVisualStyles()

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent $ScriptDir
$GameDir = Join-Path $RootDir "game_instance"
$StateFile = Join-Path $GameDir ".launcher_state.json"
$SettingsFile = Join-Path $GameDir "launcher_settings.json"
$BackupsDir = Join-Path $RootDir "artifacts\backups"
$DownloadDir = Join-Path $RootDir "artifacts\downloads"
$LogDir = Join-Path $RootDir "artifacts\launch"
$ErrorLog = Join-Path $RootDir "launcher_error.log"

$GitHubRepo = "Ryslan1209/hogwarts-1to1-mc"
$ReleasesApi = "https://api.github.com/repos/$GitHubRepo/releases/latest"
$ReleasesUrl = "https://github.com/$GitHubRepo/releases"
$RepoUrl = "https://github.com/$GitHubRepo"
$UserAgent = "Hogwarts-1to1-NativeLauncher/1.1"
$DefaultMc = Join-Path $env:APPDATA ".minecraft"

function Write-ErrorLog([string]$Msg) {
    try {
        $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
        Add-Content -Path $ErrorLog -Value "[$ts] $Msg" -Encoding UTF8
    } catch {}
}

function Load-JsonFile([string]$Path) {
    if (Test-Path -LiteralPath $Path) {
        try {
            return (Get-Content -LiteralPath $Path -Raw -Encoding UTF8 | ConvertFrom-Json)
        } catch {
            return $null
        }
    }
    return $null
}

function Save-JsonFile([string]$Path, $Obj) {
    $parent = Split-Path -Parent $Path
    if (-not (Test-Path -LiteralPath $parent)) {
        New-Item -ItemType Directory -Path $parent -Force | Out-Null
    }
    $json = $Obj | ConvertTo-Json -Depth 10
    [System.IO.File]::WriteAllText($Path, $json + "`r`n", (New-Object System.Text.UTF8Encoding($false)))
}

function Get-FileSha256([string]$Path) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    $stream = [System.IO.File]::OpenRead($Path)
    try {
        $bytes = $sha.ComputeHash($stream)
        return ([BitConverter]::ToString($bytes) -replace "-", "").ToLowerInvariant()
    } finally {
        $stream.Close()
        $sha.Dispose()
    }
}

function Extract-ZipOverwrite([string]$ZipPath, [string]$DestDir) {
    if (-not (Test-Path -LiteralPath $DestDir)) {
        New-Item -ItemType Directory -Path $DestDir -Force | Out-Null
    }
    $fullDest = [System.IO.Path]::GetFullPath($DestDir)
    $zip = [System.IO.Compression.ZipFile]::OpenRead($ZipPath)
    try {
        foreach ($entry in $zip.Entries) {
            if ([string]::IsNullOrEmpty($entry.Name)) {
                $dirPath = Join-Path $fullDest $entry.FullName
                if (-not (Test-Path -LiteralPath $dirPath)) {
                    New-Item -ItemType Directory -Path $dirPath -Force | Out-Null
                }
                continue
            }
            $targetPath = [System.IO.Path]::GetFullPath((Join-Path $fullDest $entry.FullName))
            if (-not $targetPath.StartsWith($fullDest, [System.StringComparison]::OrdinalIgnoreCase)) {
                throw "Unsafe zip entry path: $($entry.FullName)"
            }
            $parentDir = Split-Path -Parent $targetPath
            if (-not (Test-Path -LiteralPath $parentDir)) {
                New-Item -ItemType Directory -Path $parentDir -Force | Out-Null
            }
            [System.IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $targetPath, $true)
        }
    } finally {
        $zip.Dispose()
    }
}

function Format-MB([double]$Bytes) {
    return ("{0:N1} MB" -f ($Bytes / 1048576.0))
}

function Get-HttpJson([string]$Url) {
    $wc = New-Object System.Net.WebClient
    $wc.Encoding = [System.Text.Encoding]::UTF8
    $wc.Headers.Add("User-Agent", $UserAgent)
    $wc.Headers.Add("Accept", "application/vnd.github+json")
    try {
        $raw = $wc.DownloadString($Url)
        return ($raw | ConvertFrom-Json)
    } finally {
        $wc.Dispose()
    }
}

function Download-StreamToFile([string]$Url, [string]$DestPath, [double]$ExpectedSize, [scriptblock]$OnProgress) {
    $dir = Split-Path -Parent $DestPath
    if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
    $req = [System.Net.HttpWebRequest]::Create($Url)
    $req.UserAgent = $UserAgent
    $req.AllowAutoRedirect = $true
    $req.Timeout = 30000
    $req.ReadWriteTimeout = 60000
    $resp = $null
    $inS = $null
    $outS = $null
    $ok = $false
    try {
        $resp = $req.GetResponse()
        $total = if ($resp.ContentLength -gt 0) { [double]$resp.ContentLength } elseif ($ExpectedSize -gt 0) { $ExpectedSize } else { 1.0 }
        $inS = $resp.GetResponseStream()
        $outS = [System.IO.File]::Create($DestPath)
        $buf = New-Object byte[] 262144
        $done = 0L
        $t0 = [System.Diagnostics.Stopwatch]::StartNew()
        $lastUi = -200.0
        while (($n = $inS.Read($buf, 0, $buf.Length)) -gt 0) {
            $outS.Write($buf, 0, $n)
            $done += $n
            $elapsedMs = $t0.Elapsed.TotalMilliseconds
            if ($OnProgress -and ($elapsedMs - $lastUi) -ge 80.0) {
                $lastUi = $elapsedMs
                $pct = [Math]::Min(100, [Math]::Max(0, [int](($done * 100.0) / $total)))
                $spd = ($done / 1048576.0) / [Math]::Max(0.05, $t0.Elapsed.TotalSeconds)
                & $OnProgress $done $total $pct $spd
            }
        }
        $outS.Flush()
        if ($OnProgress) {
            $spd = ($done / 1048576.0) / [Math]::Max(0.05, $t0.Elapsed.TotalSeconds)
            & $OnProgress $done $done 100 $spd
        }
        $ok = $true
    } finally {
        if ($outS) { $outS.Close(); $outS.Dispose() }
        if ($inS) { $inS.Close(); $inS.Dispose() }
        if ($resp) { $resp.Close(); $resp.Dispose() }
        if (-not $ok -and (Test-Path -LiteralPath $DestPath)) {
            Remove-Item -LiteralPath $DestPath -Force -ErrorAction SilentlyContinue
        }
    }
}

function Get-LatestReleaseInfo() {
    $rel = Get-HttpJson $ReleasesApi
    $assets = @{}
    foreach ($a in $rel.assets) {
        $assets[$a.name] = $a.browser_download_url
    }
    if (-not $assets.ContainsKey("manifest.json")) {
        throw "В релизе $($rel.tag_name) отсутствует файл manifest.json!"
    }
    $manifest = Get-HttpJson $assets["manifest.json"]
    return @{
        Release = $rel
        Manifest = $manifest
        Assets = $assets
    }
}

function Parse-ForgeVersionKey([string]$Name) {
    $nums = [regex]::Matches($Name, "\d+") | ForEach-Object { [int]$_.Value }
    $k = ""
    foreach ($n in $nums) { $k += $n.ToString("D6") }
    return $k
}

function Find-ForgeVersion([string]$McDir) {
    $verRoot = Join-Path $McDir "versions"
    if (-not (Test-Path -LiteralPath $verRoot)) { return $null }
    $prefDir = Join-Path $verRoot "Forge 1.20.1"
    if (Test-Path -LiteralPath (Join-Path $prefDir "Forge 1.20.1.json")) {
        return @{ Name = "Forge 1.20.1"; Dir = $prefDir }
    }
    $cands = @()
    foreach ($sub in (Get-ChildItem -LiteralPath $verRoot -Directory -ErrorAction SilentlyContinue)) {
        $nm = $sub.Name
        $low = $nm.ToLowerInvariant()
        if ($low.Contains("1.20.1") -and $low.Contains("forge")) {
            $jf = Join-Path $sub.FullName "$nm.json"
            if (Test-Path -LiteralPath $jf) {
                $cands += [PSCustomObject]@{ Key = (Parse-ForgeVersionKey $nm); Name = $nm; Dir = $sub.FullName }
            }
        }
    }
    if ($cands.Count -eq 0) { return $null }
    $best = $cands | Sort-Object -Property Key -Descending | Select-Object -First 1
    return @{ Name = $best.Name; Dir = $best.Dir }
}

function Find-Java17([string]$McDir, [string]$Override) {
    $list = New-Object System.Collections.Generic.List[string]
    if (-not [string]::IsNullOrWhiteSpace($Override)) { $list.Add($Override) }
    $list.Add((Join-Path $McDir "runtime\java-runtime-gamma\windows\java-runtime-gamma\bin\java.exe"))
    $list.Add((Join-Path $McDir "runtime\java-runtime-gamma\windows-x64\java-runtime-gamma\bin\java.exe"))
    $list.Add((Join-Path $McDir "runtime\java-runtime-delta\windows\java-runtime-delta\bin\java.exe"))
    $list.Add((Join-Path $McDir "runtime\java-runtime-delta\windows-x64\java-runtime-delta\bin\java.exe"))
    if (-not [string]::IsNullOrWhiteSpace($env:JAVA_HOME)) {
        $list.Add((Join-Path $env:JAVA_HOME "bin\java.exe"))
    }
    foreach ($base in @(
        "C:\Program Files\Java",
        "C:\Program Files\Eclipse Adoptium",
        "C:\Program Files\Microsoft",
        "C:\Program Files\BellSoft",
        "C:\Program Files\Zulu"
    )) {
        if (Test-Path -LiteralPath $base) {
            foreach ($d in (Get-ChildItem -LiteralPath $base -Directory -ErrorAction SilentlyContinue | Sort-Object Name -Descending)) {
                if ($d.Name -match "17") {
                    $list.Add((Join-Path $d.FullName "bin\java.exe"))
                }
            }
        }
    }
    foreach ($c in $list) {
        if ($c -and (Test-Path -LiteralPath $c -PathType Leaf)) { return $c }
    }
    $cmd = Get-Command java.exe -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    return $null
}

function Detect-Environment([string]$McOverride, [string]$JavaOverride) {
    $settings = Load-JsonFile $SettingsFile
    $mc = $McOverride
    if ([string]::IsNullOrWhiteSpace($mc) -and $settings -and $settings.mc_dir) { $mc = [string]$settings.mc_dir }
    if ([string]::IsNullOrWhiteSpace($mc)) { $mc = $DefaultMc }

    $jOvr = $JavaOverride
    if ([string]::IsNullOrWhiteSpace($jOvr) -and $settings -and $settings.java_path) { $jOvr = [string]$settings.java_path }

    $forge = Find-ForgeVersion $mc
    $java = Find-Java17 $mc $jOvr
    $errs = @()
    if (-not (Test-Path -LiteralPath $mc)) { $errs += "Папка .minecraft не найдена: $mc" }
    if (-not $forge) { $errs += "Forge 1.20.1 не найден в versions/. Установите Minecraft Forge 1.20.1 один раз." }
    if (-not $java) { $errs += "Java 17 не найдена. Установите Eclipse Temurin 17 или запустите MC 1.20.1 один раз." }
    return @{
        McDir = $mc
        ForgeName = if ($forge) { $forge.Name } else { $null }
        ForgeDir = if ($forge) { $forge.Dir } else { $null }
        Java = $java
        Ok = ($errs.Count -eq 0)
        Errors = $errs
    }
}

function Test-BundleLocal([string]$Key) {
    if ($Key -eq "core_update") {
        $mods = Join-Path $GameDir "mods"
        return (Test-Path -LiteralPath (Join-Path $mods "hogwarts_core-1.0.0.jar")) -and (Test-Path -LiteralPath (Join-Path $mods "hogwarts_tooltip-1.0.0.jar"))
    }
    if ($Key -eq "world") {
        return (Test-Path -LiteralPath (Join-Path $GameDir "saves\Hogwarts_1to1\level.dat"))
    }
    if ($Key -eq "thirdparty_mods") {
        $mods = Join-Path $GameDir "mods"
        if (-not (Test-Path -LiteralPath $mods)) { return $false }
        $jars = Get-ChildItem -LiteralPath $mods -Filter "*.jar" -File -ErrorAction SilentlyContinue | Where-Object {
            -not $_.Name.StartsWith("hogwarts_core") -and -not $_.Name.StartsWith("hogwarts_tooltip")
        }
        return ($jars.Count -ge 15)
    }
    return $false
}

function Get-PendingBundles($Manifest, $State, [bool]$IncludeWorld) {
    $installed = @{}
    if ($State -and $State.bundles) {
        foreach ($p in $State.bundles.PSObject.Properties) {
            $installed[$p.Name] = [string]$p.Value
        }
    }
    $pending = @()
    foreach ($key in @("thirdparty_mods", "core_update", "world")) {
        $prop = $Manifest.bundles.PSObject.Properties[$key]
        if (-not $prop) { continue }
        if ($key -eq "world" -and -not $IncludeWorld) { continue }
        $info = $prop.Value
        $localOk = Test-BundleLocal $key
        $sameHash = ($installed.ContainsKey($key) -and $installed[$key] -eq [string]$info.sha256)
        if (-not ($localOk -and $sameHash)) {
            $pending += [PSCustomObject]@{ Key = $key; Info = $info }
        }
    }
    return $pending
}

function Test-RuleAllowed($Item) {
    if (-not $Item.rules) { return $true }
    $allow = $false
    foreach ($r in $Item.rules) {
        $match = $true
        if ($r.os) {
            if ($r.os.name -and $r.os.name -ne "windows") { $match = $false }
            if ($r.os.arch -and ($r.os.arch -notin @("x86_64", "amd64"))) { $match = $false }
        }
        if ($r.features) { $match = $false }
        if ($match) { $allow = ($r.action -eq "allow") }
    }
    return $allow
}

function Convert-MavenToPath([string]$McDir, [string]$Coord) {
    $parts = $Coord.Split(":")
    $group = $parts[0]
    $artifact = $parts[1]
    $version = $parts[2]
    $classifier = $null
    $ext = "jar"
    if ($version.Contains("@")) {
        $sp = $version.Split("@", 2); $version = $sp[0]; $ext = $sp[1]
    }
    if ($parts.Length -ge 4) {
        $classifier = $parts[3]
        if ($classifier.Contains("@")) {
            $sp = $classifier.Split("@", 2); $classifier = $sp[0]; $ext = $sp[1]
        }
    }
    $fname = if ($classifier) { "$artifact-$version-$classifier.$ext" } else { "$artifact-$version.$ext" }
    $grpPath = $group.Replace(".", "\")
    return (Join-Path $McDir "libraries\$grpPath\$artifact\$version\$fname")
}

function Get-MergedForgeMeta([string]$McDir, [string]$VerName, [string]$VerDir) {
    $metaPath = Join-Path $VerDir "$VerName.json"
    $meta = Get-Content -LiteralPath $metaPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $clientJar = Join-Path $VerDir "$VerName.jar"
    $mainClass = [string]$meta.mainClass
    $assetIndexId = if ($meta.assetIndex) { [string]$meta.assetIndex.id } else { $null }
    $libs = @()
    $jvmArgsDef = @()
    $gameArgsDef = @()

    if ($meta.inheritsFrom) {
        $parentName = [string]$meta.inheritsFrom
        $parentDir = Join-Path $McDir "versions\$parentName"
        $parentJson = Join-Path $parentDir "$parentName.json"
        if (-not (Test-Path -LiteralPath $parentJson)) {
            throw "Версия '$VerName' ссылается на '$parentName', но файл не найден: $parentJson"
        }
        $parent = Get-Content -LiteralPath $parentJson -Raw -Encoding UTF8 | ConvertFrom-Json
        if (-not $assetIndexId -and $parent.assetIndex) { $assetIndexId = [string]$parent.assetIndex.id }
        if ([string]::IsNullOrEmpty($mainClass)) { $mainClass = [string]$parent.mainClass }
        if ($meta.libraries) { $libs += $meta.libraries }
        if ($parent.libraries) { $libs += $parent.libraries }
        if ($parent.arguments -and $parent.arguments.jvm) { $jvmArgsDef += $parent.arguments.jvm }
        if ($meta.arguments -and $meta.arguments.jvm) { $jvmArgsDef += $meta.arguments.jvm }
        if ($parent.arguments -and $parent.arguments.game) { $gameArgsDef += $parent.arguments.game }
        if ($meta.arguments -and $meta.arguments.game) { $gameArgsDef += $meta.arguments.game }
        if (-not (Test-Path -LiteralPath $clientJar)) {
            $clientJar = Join-Path $parentDir "$parentName.jar"
        }
    } else {
        if ($meta.libraries) { $libs = @($meta.libraries) }
        if ($meta.arguments -and $meta.arguments.jvm) { $jvmArgsDef = @($meta.arguments.jvm) }
        if ($meta.arguments -and $meta.arguments.game) { $gameArgsDef = @($meta.arguments.game) }
    }
    if (-not (Test-Path -LiteralPath $clientJar)) {
        throw "Client JAR не найден: $clientJar"
    }
    return @{
        MainClass = $mainClass
        AssetIndexId = $assetIndexId
        ClientJar = $clientJar
        Libraries = $libs
        JvmArgsDef = $jvmArgsDef
        GameArgsDef = $gameArgsDef
    }
}

function Build-LaunchArgs($EnvInfo, [int]$RamGb, [string]$PlayerName, [bool]$QuickPlay) {
    $mcDir = $EnvInfo.McDir
    $verName = $EnvInfo.ForgeName
    $verDir = $EnvInfo.ForgeDir
    $meta = Get-MergedForgeMeta $mcDir $verName $verDir

    $cpList = New-Object System.Collections.Generic.List[string]
    $seenCp = @{}
    foreach ($lib in $meta.Libraries) {
        $lname = [string]$lib.name
        if ($lname.EndsWith(":natives-windows-arm64") -or $lname.EndsWith(":natives-windows-x86")) { continue }
        if (-not (Test-RuleAllowed $lib)) { continue }
        $path = $null
        if ($lib.downloads -and $lib.downloads.artifact -and $lib.downloads.artifact.path) {
            $path = Join-Path $mcDir ("libraries\" + ([string]$lib.downloads.artifact.path).Replace("/", "\"))
        } else {
            $path = Convert-MavenToPath $mcDir $lname
        }
        if ($path -and (Test-Path -LiteralPath $path) -and -not $seenCp.ContainsKey($path)) {
            $seenCp[$path] = $true
            $cpList.Add($path)
        }
    }
    $cpList.Add($meta.ClientJar)
    $cp = [string]::Join(";", $cpList)

    $natives = Join-Path $verDir "natives"
    if (-not (Test-Path -LiteralPath $natives)) {
        $natives = Join-Path $GameDir "natives"
        New-Item -ItemType Directory -Path $natives -Force | Out-Null
    }
    $user = $PlayerName.Trim()
    if ([string]::IsNullOrEmpty($user)) { $user = "HarryPlayer" }
    if ($user.Length -gt 16) { $user = $user.Substring(0, 16) }

    $md5 = [System.Security.Cryptography.MD5]::Create()
    $uBytes = $md5.ComputeHash([System.Text.Encoding]::UTF8.GetBytes("hogwarts.1to1.$($user.ToLowerInvariant())"))
    $offlineUuid = ([BitConverter]::ToString($uBytes) -replace "-", "").ToLowerInvariant()
    $md5.Dispose()

    $vars = @{
        "natives_directory" = $natives
        "launcher_name" = "hogwarts-1to1-launcher"
        "launcher_version" = "1.1"
        "classpath" = $cp
        "classpath_separator" = ";"
        "library_directory" = (Join-Path $mcDir "libraries")
        "auth_player_name" = $user
        "version_name" = $verName
        "game_directory" = $GameDir
        "assets_root" = (Join-Path $mcDir "assets")
        "assets_index_name" = $meta.AssetIndexId
        "auth_uuid" = $offlineUuid
        "auth_access_token" = "0"
        "clientid" = "0"
        "auth_xuid" = "0"
        "user_type" = "legacy"
        "version_type" = "release"
        "resolution_width" = "1440"
        "resolution_height" = "900"
    }

    function Expand-Vars([string]$S) {
        return [regex]::Replace($S, '\$\{(\w+)\}', {
            param($m)
            $k = $m.Groups[1].Value
            if ($vars.ContainsKey($k)) { return [string]$vars[$k] }
            return $m.Value
        })
    }

    $ramClamped = [Math]::Max(2, [Math]::Min(16, $RamGb))
    $argsOut = New-Object System.Collections.Generic.List[string]
    $argsOut.Add("-Xms1G")
    $argsOut.Add("-Xmx${ramClamped}G")
    $argsOut.Add("-XX:+UseG1GC")
    foreach ($item in $meta.JvmArgsDef) {
        if ($item -is [string]) {
            $argsOut.Add((Expand-Vars $item))
        } elseif (Test-RuleAllowed $item) {
            $vals = if ($item.values) { $item.values } else { $item.value }
            foreach ($x in @($vals)) {
                $argsOut.Add((Expand-Vars ([string]$x)))
            }
        }
    }
    $argsOut.Add($meta.MainClass)
    foreach ($item in $meta.GameArgsDef) {
        if ($item -is [string]) {
            $argsOut.Add((Expand-Vars $item))
        } elseif (Test-RuleAllowed $item) {
            $vals = if ($item.values) { $item.values } else { $item.value }
            foreach ($x in @($vals)) {
                $argsOut.Add((Expand-Vars ([string]$x)))
            }
        }
    }
    $argsOut.Add("--width"); $argsOut.Add("1440")
    $argsOut.Add("--height"); $argsOut.Add("900")
    if ($QuickPlay -and (Test-Path -LiteralPath (Join-Path $GameDir "saves\Hogwarts_1to1\level.dat"))) {
        $argsOut.Add("--quickPlaySingleplayer")
        $argsOut.Add("Hogwarts_1to1")
    }
    return $argsOut
}

function Quote-Arg([string]$A) {
    if ($A -match '[\s";]') {
        $esc = $A -replace '"', '\"'
        if ($esc.EndsWith('\')) { $esc += '\' }
        return '"' + $esc + '"'
    }
    return $A
}

function Prepare-GameOptions([bool]$EnableShaders, [string]$ShaderPack) {
    if (-not (Test-Path -LiteralPath $GameDir)) {
        New-Item -ItemType Directory -Path $GameDir -Force | Out-Null
    }
    $optsPath = Join-Path $GameDir "options.txt"
    if (-not (Test-Path -LiteralPath $optsPath)) {
        $lines = @(
            "lang:ru_ru",
            "pauseOnLostFocus:false",
            "renderDistance:12",
            "simulationDistance:10",
            "fov:0.0",
            "gamma:0.65",
            "guiScale:3",
            "soundCategory_master:0.8",
            "soundCategory_music:0.25",
            "soundCategory_block:1.0",
            "tutorialStep:none",
            "joinedFirstServer:true",
            "onboardAccessibility:false"
        )
        [System.IO.File]::WriteAllLines($optsPath, $lines, (New-Object System.Text.UTF8Encoding($false)))
    }
    $oculusCfg = Join-Path $GameDir "config\oculus.properties"
    $oculusDir = Split-Path -Parent $oculusCfg
    if (-not (Test-Path -LiteralPath $oculusDir)) {
        New-Item -ItemType Directory -Path $oculusDir -Force | Out-Null
    }
    $shStr = if ($EnableShaders) { "true" } else { "false" }
    [System.IO.File]::WriteAllText($oculusCfg, "enableShaders=$shStr`nshaderPack=$ShaderPack`n", (New-Object System.Text.UTF8Encoding($false)))
}

# ============================================================================
# CLI Modes (-CheckOnly / -DryRun)
# ============================================================================
try {
    if ($CheckOnly) {
        Write-Output "Checking latest release from $RepoUrl ..."
        $info = Get-LatestReleaseInfo
        $rel = $info.Release
        $man = $info.Manifest
        $assets = $info.Assets
        Write-Output "LATEST RELEASE: $($rel.tag_name) (manifest version: $($man.version))"
        foreach ($prop in $man.bundles.PSObject.Properties) {
            $k = $prop.Name
            $b = $prop.Value
            $url = if ($b.url) { [string]$b.url } else { $assets[[string]$b.file] }
            $shortSha = ([string]$b.sha256).Substring(0, [Math]::Min(12, ([string]$b.sha256).Length))
            Write-Output "  - ${k}: $($b.file) | $(Format-MB $b.size) | sha256=${shortSha}... | url_ok=$([bool]$url)"
            if (-not $url) { exit 1 }
        }
        $envInfo = Detect-Environment "" ""
        Write-Output "LOCAL ENV: mc_dir=$($envInfo.McDir) forge=$($envInfo.ForgeName) java=$($envInfo.Java) ok=$($envInfo.Ok)"
        Write-Output "NATIVE CHECK-ONLY OK!"
        exit 0
    }

    if ($DryRun) {
        $envInfo = Detect-Environment "" ""
        Write-Output "ENV mc_dir=$($envInfo.McDir) version=$($envInfo.ForgeName) java=$($envInfo.Java) ok=$($envInfo.Ok)"
        if (-not $envInfo.Ok) {
            foreach ($e in $envInfo.Errors) { Write-Output "ERROR: $e" }
            exit 1
        }
        $launchArgs = Build-LaunchArgs $envInfo 6 "HarryPlayer" $true
        Write-Output "NATIVE DRY-RUN OK, args=$($launchArgs.Count)"
        exit 0
    }

    if ($TestLaunch) {
        $envInfo = Detect-Environment "" ""
        if (-not $envInfo.Ok) { throw ($envInfo.Errors -join "; ") }
        Prepare-GameOptions $false "ComplementaryReimagined_r5.5.1.zip"
        $launchArgs = Build-LaunchArgs $envInfo 6 "HarryPlayer" $true
        $ao = @($launchArgs | Where-Object { $_ -eq "--add-opens" }).Count
        $ae = @($launchArgs | Where-Object { $_ -eq "--add-exports" }).Count
        Write-Output "JVM CHECK: --add-opens=$ao --add-exports=$ae total_args=$($launchArgs.Count)"
        if ($ao -lt 2 -or $ae -lt 2) { throw "Missing repeated --add-opens/--add-exports!" }
        if (-not (Test-Path -LiteralPath $LogDir)) { New-Item -ItemType Directory -Path $LogDir -Force | Out-Null }
        $logOut = Join-Path $LogDir "test_launch_stdout.log"
        $logErr = Join-Path $LogDir "test_launch_stderr.log"
        Remove-Item $logOut, $logErr -Force -ErrorAction SilentlyContinue
        $argLine = ($launchArgs | ForEach-Object { Quote-Arg $_ }) -join " "
        $proc = Start-Process -FilePath $envInfo.Java -ArgumentList $argLine -WorkingDirectory $GameDir -WindowStyle Hidden -RedirectStandardOutput $logOut -RedirectStandardError $logErr -PassThru
        $alive = $true
        for ($i = 0; $i -lt 60; $i++) {
            Start-Sleep -Milliseconds 100
            if ($proc.HasExited) { $alive = $false; break }
        }
        $stdout = if (Test-Path $logOut) { Get-Content $logOut -Raw -ErrorAction SilentlyContinue } else { "" }
        $stderr = if (Test-Path $logErr) { Get-Content $logErr -Raw -ErrorAction SilentlyContinue } else { "" }
        if (-not $alive) {
            Write-Output "TEST LAUNCH EXITED EARLY code=$($proc.ExitCode)"
            if ($stderr) { Write-Output "STDERR: $stderr" }
            if ($stdout) { Write-Output "STDOUT: $stdout" }
            exit 1
        }
        Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
        $hasBoot = ($stdout -match "ModLauncher|BootstrapLauncher|loading|FML") -or ($stderr -match "ModLauncher|BootstrapLauncher|FML")
        $hasMainErr = ($stderr -match "Could not find or load main class") -or ($stdout -match "Could not find or load main class")
        Write-Output "TEST LAUNCH ALIVE AFTER 6s! pid=$($proc.Id) hasBoot=$hasBoot hasMainErr=$hasMainErr"
        Write-Output "STDOUT HEAD: $($stdout.Substring(0, [Math]::Min(450, $stdout.Length)))"
        if ($hasMainErr) { exit 1 }
        Remove-Item $logOut, $logErr -Force -ErrorAction SilentlyContinue
        exit 0
    }

    if ($PlayNow) {
        $settings = Load-JsonFile $SettingsFile
        $mcOvr = if ($settings -and $settings.mc_dir) { [string]$settings.mc_dir } else { "" }
        $jOvr = if ($settings -and $settings.java_path) { [string]$settings.java_path } else { "" }
        $envInfo = Detect-Environment $mcOvr $jOvr
        if (-not $envInfo.Ok) { throw ($envInfo.Errors -join "`r`n") }
        $ramNum = if ($settings -and $settings.ram_gb) { [int]$settings.ram_gb } else { 6 }
        $player = if ($settings -and $settings.player_name) { [string]$settings.player_name } else { "HarryPlayer" }
        $shOn = [bool]($settings -and $settings.shaders)
        $shPack = if ($settings -and $settings.shader_pack) { [string]$settings.shader_pack } else { "ComplementaryReimagined_r5.5.1.zip" }
        $qp = if ($settings -and $null -ne $settings.quickplay) { [bool]$settings.quickplay } else { $true }
        Prepare-GameOptions $shOn $shPack
        $launchArgs = Build-LaunchArgs $envInfo $ramNum $player $qp
        $argLine = ($launchArgs | ForEach-Object { Quote-Arg $_ }) -join " "
        if (-not (Test-Path -LiteralPath $LogDir)) { New-Item -ItemType Directory -Path $LogDir -Force | Out-Null }
        $logOut = Join-Path $LogDir "client_stdout.log"
        $logErr = Join-Path $LogDir "client_stderr.log"
        $proc = Start-Process -FilePath $envInfo.Java -ArgumentList $argLine -WorkingDirectory $GameDir -WindowStyle Hidden -RedirectStandardOutput $logOut -RedirectStandardError $logErr -PassThru
        Start-Sleep -Milliseconds 2500
        if ($proc.HasExited) {
            $errTxt = if (Test-Path $logErr) { (Get-Content $logErr -Raw -ErrorAction SilentlyContinue) } else { "" }
            $outTxt = if (Test-Path $logOut) { (Get-Content $logOut -Raw -ErrorAction SilentlyContinue) } else { "" }
            throw "Minecraft завершился сразу (код $($proc.ExitCode)).`r`n$errTxt`r`n$outTxt"
        }
        Write-Output "LAUNCHED Forge 1.20.1 ($($envInfo.ForgeName)) pid=$($proc.Id) log=$logOut"
        exit 0
    }

    if ($TestDownloadCore) {
        $info = Get-LatestReleaseInfo
        $b = $info.Manifest.bundles.core_update
        $fname = [string]$b.file
        $url = if ($b.url) { [string]$b.url } else { $info.Assets[$fname] }
        $dest = Join-Path $DownloadDir $fname
        Write-Output "DOWNLOADING $fname ($(Format-MB $b.size)) from $url ..."
        Download-StreamToFile $url $dest ([double]$b.size) $null
        $gotSha = Get-FileSha256 $dest
        $wantSha = ([string]$b.sha256).ToLowerInvariant()
        Write-Output "SHA256 got=$gotSha want=$wantSha match=$($gotSha -eq $wantSha)"
        if ($gotSha -ne $wantSha) { throw "SHA-256 mismatch!" }
        Extract-ZipOverwrite $dest $RootDir
        Remove-Item -LiteralPath $dest -Force -ErrorAction SilentlyContinue
        $jar1 = Join-Path $GameDir "mods\hogwarts_core-1.0.0.jar"
        $jar2 = Join-Path $GameDir "mods\hogwarts_tooltip-1.0.0.jar"
        if (-not ((Test-Path -LiteralPath $jar1) -and (Test-Path -LiteralPath $jar2))) {
            throw "Extracted JARs missing!"
        }
        Write-Output "TEST DOWNLOAD CORE OK! hogwarts_core=$((Get-Item $jar1).Length) bytes, hogwarts_tooltip=$((Get-Item $jar2).Length) bytes"
        exit 0
    }

    # ============================================================================
    # Dark Hogwarts WinForms GUI
    # ============================================================================
    $colBg = [System.Drawing.ColorTranslator]::FromHtml("#12151E")
    $colPanel = [System.Drawing.ColorTranslator]::FromHtml("#1A1F2C")
    $colPanelAlt = [System.Drawing.ColorTranslator]::FromHtml("#212838")
    $colGold = [System.Drawing.ColorTranslator]::FromHtml("#D8B25C")
    $colGoldDim = [System.Drawing.ColorTranslator]::FromHtml("#9C8144")
    $colText = [System.Drawing.ColorTranslator]::FromHtml("#EFE7D6")
    $colMuted = [System.Drawing.ColorTranslator]::FromHtml("#9AA4B8")
    $colGreen = [System.Drawing.ColorTranslator]::FromHtml("#3FA86F")
    $colRed = [System.Drawing.ColorTranslator]::FromHtml("#D95B5B")
    $colBlue = [System.Drawing.ColorTranslator]::FromHtml("#5D8FE0")
    $colLogBg = [System.Drawing.ColorTranslator]::FromHtml("#0D1017")
    $colBorder = [System.Drawing.ColorTranslator]::FromHtml("#2B3245")

    $settings = Load-JsonFile $SettingsFile
    $state = Load-JsonFile $StateFile
    $latestState = @{ Release = $null; Manifest = $null; Assets = @{} }

    $form = New-Object System.Windows.Forms.Form
    $form.Text = "Hogwarts 1:1 — Mini-Launcher"
    $form.Size = New-Object System.Drawing.Size(780, 645)
    $form.StartPosition = "CenterScreen"
    $form.FormBorderStyle = "FixedDialog"
    $form.MaximizeBox = $false
    $form.BackColor = $colBg
    $form.ForeColor = $colText
    $form.Font = New-Object System.Drawing.Font("Segoe UI", 9)

    # ---- HEADER ----
    $hdr = New-Object System.Windows.Forms.Panel
    $hdr.SetBounds(14, 12, 736, 72)
    $hdr.BackColor = $colPanel
    $form.Controls.Add($hdr)

    $lblTitle = New-Object System.Windows.Forms.Label
    $lblTitle.Text = "HOGWARTS 1:1  —  MINI-LAUNCHER"
    $lblTitle.SetBounds(18, 12, 470, 30)
    $lblTitle.Font = New-Object System.Drawing.Font("Segoe UI", 15, [System.Drawing.FontStyle]::Bold)
    $lblTitle.ForeColor = $colGold
    $hdr.Controls.Add($lblTitle)

    $lblSub = New-Object System.Windows.Forms.Label
    $lblSub.Text = "Minecraft Forge 1.20.1  •  GitHub: $GitHubRepo  •  Без Python"
    $lblSub.SetBounds(19, 44, 480, 20)
    $lblSub.ForeColor = $colMuted
    $hdr.Controls.Add($lblSub)

    $localVerTxt = if ($state -and $state.version) { [string]$state.version } else { "нет" }
    $lblLocalVer = New-Object System.Windows.Forms.Label
    $lblLocalVer.Text = "Установлено: $localVerTxt"
    $lblLocalVer.SetBounds(510, 14, 210, 22)
    $lblLocalVer.TextAlign = "TopRight"
    $lblLocalVer.Font = New-Object System.Drawing.Font("Segoe UI", 9, [System.Drawing.FontStyle]::Bold)
    $lblLocalVer.ForeColor = $colText
    $hdr.Controls.Add($lblLocalVer)

    $lblRemoteVer = New-Object System.Windows.Forms.Label
    $lblRemoteVer.Text = "GitHub: нажмите «Проверить»"
    $lblRemoteVer.SetBounds(500, 40, 220, 20)
    $lblRemoteVer.TextAlign = "TopRight"
    $lblRemoteVer.ForeColor = $colMuted
    $hdr.Controls.Add($lblRemoteVer)

    # ---- ENVIRONMENT PANEL ----
    $envPanel = New-Object System.Windows.Forms.Panel
    $envPanel.SetBounds(14, 94, 736, 94)
    $envPanel.BackColor = $colPanel
    $envPanel.BorderStyle = "FixedSingle"
    $form.Controls.Add($envPanel)

    $lblEnvTitle = New-Object System.Windows.Forms.Label
    $lblEnvTitle.Text = "ОКРУЖЕНИЕ"
    $lblEnvTitle.SetBounds(14, 8, 200, 18)
    $lblEnvTitle.Font = New-Object System.Drawing.Font("Segoe UI", 9, [System.Drawing.FontStyle]::Bold)
    $lblEnvTitle.ForeColor = $colGold
    $envPanel.Controls.Add($lblEnvTitle)

    $lblForge = New-Object System.Windows.Forms.Label
    $lblForge.SetBounds(14, 30, 265, 20)
    $lblForge.ForeColor = $colMuted
    $envPanel.Controls.Add($lblForge)

    $lblJava = New-Object System.Windows.Forms.Label
    $lblJava.SetBounds(285, 30, 160, 20)
    $lblJava.ForeColor = $colMuted
    $envPanel.Controls.Add($lblJava)

    $lblPack = New-Object System.Windows.Forms.Label
    $lblPack.SetBounds(450, 30, 270, 20)
    $lblPack.ForeColor = $colMuted
    $envPanel.Controls.Add($lblPack)

    $lblMc = New-Object System.Windows.Forms.Label
    $lblMc.Text = ".minecraft:"
    $lblMc.SetBounds(14, 60, 72, 22)
    $lblMc.ForeColor = $colMuted
    $envPanel.Controls.Add($lblMc)

    $txtMcDir = New-Object System.Windows.Forms.TextBox
    $txtMcDir.SetBounds(88, 58, 540, 24)
    $txtMcDir.BackColor = $colPanelAlt
    $txtMcDir.ForeColor = $colText
    $txtMcDir.BorderStyle = "FixedSingle"
    $txtMcDir.Text = if ($settings -and $settings.mc_dir) { [string]$settings.mc_dir } else { $DefaultMc }
    $envPanel.Controls.Add($txtMcDir)

    $btnBrowseMc = New-Object System.Windows.Forms.Button
    $btnBrowseMc.Text = "Обзор..."
    $btnBrowseMc.SetBounds(636, 57, 84, 25)
    $btnBrowseMc.FlatStyle = "Flat"
    $btnBrowseMc.FlatAppearance.BorderColor = $colBorder
    $btnBrowseMc.BackColor = $colPanelAlt
    $btnBrowseMc.ForeColor = $colText
    $btnBrowseMc.Cursor = [System.Windows.Forms.Cursors]::Hand
    $envPanel.Controls.Add($btnBrowseMc)

    # ---- OPTIONS PANEL ----
    $optPanel = New-Object System.Windows.Forms.Panel
    $optPanel.SetBounds(14, 198, 736, 114)
    $optPanel.BackColor = $colPanel
    $optPanel.BorderStyle = "FixedSingle"
    $form.Controls.Add($optPanel)

    $lblOptTitle = New-Object System.Windows.Forms.Label
    $lblOptTitle.Text = "ПАРАМЕТРЫ ЗАПУСКА И ОБНОВЛЕНИЯ"
    $lblOptTitle.SetBounds(14, 8, 350, 18)
    $lblOptTitle.Font = New-Object System.Drawing.Font("Segoe UI", 9, [System.Drawing.FontStyle]::Bold)
    $lblOptTitle.ForeColor = $colGold
    $optPanel.Controls.Add($lblOptTitle)

    $lblPlayer = New-Object System.Windows.Forms.Label
    $lblPlayer.Text = "Ник игрока:"
    $lblPlayer.SetBounds(14, 34, 82, 22)
    $optPanel.Controls.Add($lblPlayer)

    $txtPlayer = New-Object System.Windows.Forms.TextBox
    $txtPlayer.SetBounds(98, 32, 180, 24)
    $txtPlayer.BackColor = $colPanelAlt
    $txtPlayer.ForeColor = $colText
    $txtPlayer.BorderStyle = "FixedSingle"
    $txtPlayer.Text = if ($settings -and $settings.player_name) { [string]$settings.player_name } else { "HarryPlayer" }
    $optPanel.Controls.Add($txtPlayer)

    $lblRam = New-Object System.Windows.Forms.Label
    $lblRam.Text = "Память RAM:"
    $lblRam.SetBounds(320, 34, 90, 22)
    $optPanel.Controls.Add($lblRam)

    $cmbRam = New-Object System.Windows.Forms.ComboBox
    $cmbRam.SetBounds(415, 32, 95, 24)
    $cmbRam.DropDownStyle = "DropDownList"
    $cmbRam.BackColor = $colPanelAlt
    $cmbRam.ForeColor = $colText
    [void]$cmbRam.Items.AddRange(@("4 GB", "6 GB", "8 GB", "10 GB", "12 GB"))
    $ramInit = if ($settings -and $settings.ram_gb) { "$($settings.ram_gb) GB" } else { "6 GB" }
    $cmbRam.SelectedItem = if ($cmbRam.Items.Contains($ramInit)) { $ramInit } else { "6 GB" }
    $optPanel.Controls.Add($cmbRam)

    $chkShaders = New-Object System.Windows.Forms.CheckBox
    $chkShaders.Text = "Включить шейдеры"
    $chkShaders.SetBounds(14, 62, 175, 22)
    $chkShaders.Checked = [bool]($settings -and $settings.shaders)
    $optPanel.Controls.Add($chkShaders)

    $cmbShader = New-Object System.Windows.Forms.ComboBox
    $cmbShader.SetBounds(320, 61, 310, 24)
    $cmbShader.DropDownStyle = "DropDownList"
    $cmbShader.BackColor = $colPanelAlt
    $cmbShader.ForeColor = $colText
    [void]$cmbShader.Items.AddRange(@("ComplementaryReimagined_r5.5.1.zip", "Fantasy_Shaders_v1.0.zip"))
    $shInit = if ($settings -and $settings.shader_pack) { [string]$settings.shader_pack } else { "ComplementaryReimagined_r5.5.1.zip" }
    $cmbShader.SelectedItem = if ($cmbShader.Items.Contains($shInit)) { $shInit } else { "ComplementaryReimagined_r5.5.1.zip" }
    $optPanel.Controls.Add($cmbShader)

    $chkQuick = New-Object System.Windows.Forms.CheckBox
    $chkQuick.Text = "Сразу загружать мир Hogwarts_1to1"
    $chkQuick.SetBounds(14, 86, 265, 22)
    $chkQuick.Checked = if ($settings -and $null -ne $settings.quickplay) { [bool]$settings.quickplay } else { $true }
    $optPanel.Controls.Add($chkQuick)

    $chkWorld = New-Object System.Windows.Forms.CheckBox
    $chkWorld.Text = "Обновлять мир (сделает резервную копию)"
    $chkWorld.SetBounds(320, 86, 330, 22)
    $chkWorld.Checked = $true
    $optPanel.Controls.Add($chkWorld)

    # ---- ACTION BUTTONS ----
    $btnCheck = New-Object System.Windows.Forms.Button
    $btnCheck.Text = "Проверить обновления"
    $btnCheck.SetBounds(14, 322, 185, 42)
    $btnCheck.FlatStyle = "Flat"
    $btnCheck.FlatAppearance.BorderColor = $colBorder
    $btnCheck.BackColor = $colPanelAlt
    $btnCheck.ForeColor = $colText
    $btnCheck.Font = New-Object System.Drawing.Font("Segoe UI", 9.5, [System.Drawing.FontStyle]::Bold)
    $btnCheck.Cursor = [System.Windows.Forms.Cursors]::Hand
    $form.Controls.Add($btnCheck)

    $btnUpdate = New-Object System.Windows.Forms.Button
    $btnUpdate.Text = "Установить / Обновить с GitHub"
    $btnUpdate.SetBounds(208, 322, 262, 42)
    $btnUpdate.FlatStyle = "Flat"
    $btnUpdate.FlatAppearance.BorderSize = 0
    $btnUpdate.BackColor = $colGoldDim
    $btnUpdate.ForeColor = [System.Drawing.Color]::FromArgb(18, 20, 26)
    $btnUpdate.Font = New-Object System.Drawing.Font("Segoe UI", 9.5, [System.Drawing.FontStyle]::Bold)
    $btnUpdate.Cursor = [System.Windows.Forms.Cursors]::Hand
    $form.Controls.Add($btnUpdate)

    $btnPlay = New-Object System.Windows.Forms.Button
    $btnPlay.Text = "ИГРАТЬ В ХОГВАРТС 1:1"
    $btnPlay.SetBounds(479, 322, 271, 42)
    $btnPlay.FlatStyle = "Flat"
    $btnPlay.FlatAppearance.BorderSize = 0
    $btnPlay.BackColor = $colGreen
    $btnPlay.ForeColor = [System.Drawing.Color]::White
    $btnPlay.Font = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Bold)
    $btnPlay.Cursor = [System.Windows.Forms.Cursors]::Hand
    $form.Controls.Add($btnPlay)

    # ---- STATUS & PROGRESS ----
    $lblStatus = New-Object System.Windows.Forms.Label
    $lblStatus.Text = "Готов к работе."
    $lblStatus.SetBounds(16, 372, 732, 20)
    $lblStatus.ForeColor = $colMuted
    $form.Controls.Add($lblStatus)

    $progress = New-Object System.Windows.Forms.ProgressBar
    $progress.SetBounds(14, 394, 736, 18)
    $progress.Minimum = 0
    $progress.Maximum = 100
    $progress.Style = "Continuous"
    $form.Controls.Add($progress)

    # ---- LOG BOX ----
    $txtLog = New-Object System.Windows.Forms.TextBox
    $txtLog.SetBounds(14, 420, 736, 146)
    $txtLog.Multiline = $true
    $txtLog.ReadOnly = $true
    $txtLog.ScrollBars = "Vertical"
    $txtLog.BackColor = $colLogBg
    $txtLog.ForeColor = [System.Drawing.ColorTranslator]::FromHtml("#D9DFEB")
    $txtLog.BorderStyle = "FixedSingle"
    $txtLog.Font = New-Object System.Drawing.Font("Consolas", 9)
    $form.Controls.Add($txtLog)

    # ---- FOOTER ----
    $btnOpenWorld = New-Object System.Windows.Forms.Button
    $btnOpenWorld.Text = "Папка мира"
    $btnOpenWorld.SetBounds(14, 574, 110, 26)
    $btnOpenWorld.FlatStyle = "Flat"
    $btnOpenWorld.FlatAppearance.BorderColor = $colBorder
    $btnOpenWorld.BackColor = $colPanel
    $btnOpenWorld.ForeColor = $colMuted
    $btnOpenWorld.Cursor = [System.Windows.Forms.Cursors]::Hand
    $form.Controls.Add($btnOpenWorld)

    $btnOpenGh = New-Object System.Windows.Forms.Button
    $btnOpenGh.Text = "Открыть GitHub"
    $btnOpenGh.SetBounds(132, 574, 130, 26)
    $btnOpenGh.FlatStyle = "Flat"
    $btnOpenGh.FlatAppearance.BorderColor = $colBorder
    $btnOpenGh.BackColor = $colPanel
    $btnOpenGh.ForeColor = $colMuted
    $btnOpenGh.Cursor = [System.Windows.Forms.Cursors]::Hand
    $form.Controls.Add($btnOpenGh)

    $lblFooter = New-Object System.Windows.Forms.Label
    $lblFooter.Text = "Изолированная папка: game_instance/  (личные миры и моды не затрагиваются)"
    $lblFooter.SetBounds(280, 578, 470, 20)
    $lblFooter.TextAlign = "TopRight"
    $lblFooter.ForeColor = [System.Drawing.ColorTranslator]::FromHtml("#687285")
    $form.Controls.Add($lblFooter)

    function Add-Log([string]$Msg) {
        $ts = Get-Date -Format "HH:mm:ss"
        $txtLog.AppendText("[$ts] $Msg`r`n")
        $txtLog.SelectionStart = $txtLog.TextLength
        $txtLog.ScrollToCaret()
        [System.Windows.Forms.Application]::DoEvents()
    }

    function Set-Status([string]$Msg, $Color) {
        $lblStatus.Text = $Msg
        $lblStatus.ForeColor = $Color
    }

    function Save-UiSettings() {
        $ramNum = [int](($cmbRam.SelectedItem.ToString().Split(" "))[0])
        Save-JsonFile $SettingsFile ([ordered]@{
            player_name = if ([string]::IsNullOrWhiteSpace($txtPlayer.Text)) { "HarryPlayer" } else { $txtPlayer.Text.Trim() }
            ram_gb = $ramNum
            shaders = [bool]$chkShaders.Checked
            shader_pack = $cmbShader.SelectedItem.ToString()
            quickplay = [bool]$chkQuick.Checked
            mc_dir = $txtMcDir.Text.Trim()
            java_path = if ($settings -and $settings.java_path) { [string]$settings.java_path } else { "" }
        })
    }

    function Refresh-EnvUi() {
        $jOvr = if ($settings -and $settings.java_path) { [string]$settings.java_path } else { "" }
        $e = Detect-Environment $txtMcDir.Text.Trim() $jOvr
        if ($e.ForgeName) {
            $lblForge.Text = "Forge: $($e.ForgeName)"
            $lblForge.ForeColor = $colGreen
        } else {
            $lblForge.Text = "Forge 1.20.1: НЕ НАЙДЕН"
            $lblForge.ForeColor = $colRed
        }
        if ($e.Java) {
            $lblJava.Text = "Java 17: OK"
            $lblJava.ForeColor = $colGreen
        } else {
            $lblJava.Text = "Java 17: НЕ НАЙДЕНА"
            $lblJava.ForeColor = $colRed
        }
        $hasCore = Test-BundleLocal "core_update"
        $hasWorld = Test-BundleLocal "world"
        $hasTp = Test-BundleLocal "thirdparty_mods"
        if ($hasCore -and $hasWorld -and $hasTp) {
            $lblPack.Text = "Сборка: УСТАНОВЛЕНА"
            $lblPack.ForeColor = $colGreen
        } else {
            $miss = @()
            if (-not $hasTp) { $miss += "моды" }
            if (-not $hasCore) { $miss += "ядро" }
            if (-not $hasWorld) { $miss += "мир" }
            $lblPack.Text = "Нужно скачать: " + ($miss -join ", ")
            $lblPack.ForeColor = $colGold
        }
        return $e
    }

    function Set-ButtonsEnabled([bool]$Enabled) {
        $btnCheck.Enabled = $Enabled
        $btnUpdate.Enabled = $Enabled
        $btnPlay.Enabled = $Enabled
    }

    function Do-CheckUpdates() {
        Set-ButtonsEnabled $false
        Set-Status "Проверка последнего релиза на GitHub..." $colBlue
        [System.Windows.Forms.Application]::DoEvents()
        try {
            $info = Get-LatestReleaseInfo
            $latestState.Release = $info.Release
            $latestState.Manifest = $info.Manifest
            $latestState.Assets = $info.Assets
            $ver = [string]$info.Manifest.version
            $curState = Load-JsonFile $StateFile
            $pending = @(Get-PendingBundles $info.Manifest $curState ([bool]$chkWorld.Checked))
            $lblRemoteVer.Text = "GitHub: $ver"
            if ($pending.Count -gt 0) {
                $totalSz = 0.0
                $names = @()
                foreach ($p in $pending) { $totalSz += [double]$p.Info.size; $names += $p.Key }
                $lblRemoteVer.ForeColor = $colGold
                $btnUpdate.BackColor = $colGold
                Add-Log "Доступно обновление ${ver}: $($names -join ', ') ($(Format-MB $totalSz))."
                Set-Status "Доступно обновление $ver ($(Format-MB $totalSz)) — нажмите «Установить / Обновить»." $colGold
            } else {
                $lblRemoteVer.ForeColor = $colGreen
                $btnUpdate.BackColor = $colPanelAlt
                $btnUpdate.ForeColor = $colText
                Add-Log "Установлена актуальная версия $ver!"
                Set-Status "Всё актуально ($ver). Можно играть!" $colGreen
            }
        } catch {
            Add-Log "Ошибка проверки GitHub: $($_.Exception.Message)"
            $lblRemoteVer.Text = "GitHub: ошибка"
            $lblRemoteVer.ForeColor = $colRed
            Set-Status "Не удалось связаться с GitHub (проверьте интернет)." $colRed
        } finally {
            [void](Refresh-EnvUi)
            Set-ButtonsEnabled $true
        }
    }

    function Download-FileWithProgress([string]$Url, [string]$DestPath, [double]$ExpectedSize, [string]$Label) {
        Download-StreamToFile $Url $DestPath $ExpectedSize {
            param($doneBytes, $totBytes, $pctVal, $spdMbs)
            $progress.Value = $pctVal
            Set-Status ("Скачивание ${Label}: " + (Format-MB $doneBytes) + " / " + (Format-MB $totBytes) + " ($pctVal%, " + ("{0:N1}" -f $spdMbs) + " MB/s)") $colBlue
            [System.Windows.Forms.Application]::DoEvents()
        }
    }

    function Do-InstallUpdate() {
        Save-UiSettings
        Set-ButtonsEnabled $false
        $progress.Value = 0
        try {
            if (-not $latestState.Manifest) {
                Do-CheckUpdates
                Set-ButtonsEnabled $false
            }
            if (-not $latestState.Manifest) { return }
            $man = $latestState.Manifest
            $assets = $latestState.Assets
            $ver = [string]$man.version
            $curState = Load-JsonFile $StateFile
            $hashMap = @{}
            if ($curState -and $curState.bundles) {
                foreach ($p in $curState.bundles.PSObject.Properties) { $hashMap[$p.Name] = [string]$p.Value }
            }
            $pending = @(Get-PendingBundles $man $curState ([bool]$chkWorld.Checked))
            if ($pending.Count -eq 0) {
                Add-Log "Все файлы уже актуальны ($ver)."
                Set-Status "Всё актуально ($ver)." $colGreen
                return
            }

            foreach ($item in $pending) {
                $key = $item.Key
                $info = $item.Info
                $fname = [string]$info.file
                $url = if ($info.url) { [string]$info.url } else { $assets[$fname] }
                if (-not $url) { throw "Не найден URL для $fname" }
                $dest = Join-Path $DownloadDir $fname
                Add-Log "Скачивание '$key' ($fname, $(Format-MB $info.size))..."
                Download-FileWithProgress $url $dest ([double]$info.size) $fname

                Set-Status "Проверка SHA-256 для $fname..." $colGold
                [System.Windows.Forms.Application]::DoEvents()
                $gotSha = Get-FileSha256 $dest
                $wantSha = ([string]$info.sha256).ToLowerInvariant()
                if (-not [string]::IsNullOrEmpty($wantSha) -and $gotSha -ne $wantSha) {
                    Remove-Item -LiteralPath $dest -Force -ErrorAction SilentlyContinue
                    throw "SHA-256 не совпал для ${fname}: $gotSha != $wantSha"
                }

                if ($key -eq "world") {
                    $worldDir = Join-Path $GameDir "saves\Hogwarts_1to1"
                    if (Test-Path -LiteralPath $worldDir) {
                        $bkp = Join-Path $BackupsDir "Hogwarts_1to1_prev"
                        if (-not (Test-Path -LiteralPath $BackupsDir)) { New-Item -ItemType Directory -Path $BackupsDir -Force | Out-Null }
                        if (Test-Path -LiteralPath $bkp) { Remove-Item -LiteralPath $bkp -Recurse -Force -ErrorAction SilentlyContinue }
                        Add-Log "Создаю резервную копию мира -> $bkp"
                        Move-Item -LiteralPath $worldDir -Destination $bkp
                    }
                }
                if ($key -eq "core_update") {
                    $modsDir = Join-Path $GameDir "mods"
                    if (Test-Path -LiteralPath $modsDir) {
                        Get-ChildItem -LiteralPath $modsDir -Filter "hogwarts_core*.jar" | Remove-Item -Force -ErrorAction SilentlyContinue
                        Get-ChildItem -LiteralPath $modsDir -Filter "hogwarts_tooltip*.jar" | Remove-Item -Force -ErrorAction SilentlyContinue
                    }
                }

                Set-Status "Распаковка $fname..." $colGold
                Add-Log "Распаковка $fname..."
                [System.Windows.Forms.Application]::DoEvents()
                Extract-ZipOverwrite $dest $RootDir
                Remove-Item -LiteralPath $dest -Force -ErrorAction SilentlyContinue

                $hashMap[$key] = $wantSha
                Save-JsonFile $StateFile ([ordered]@{ version = $ver; bundles = $hashMap })
                Add-Log "Пакет '$key' успешно установлен!"
            }

            $progress.Value = 100
            $lblLocalVer.Text = "Установлено: $ver"
            $lblRemoteVer.Text = "GitHub: $ver"
            $lblRemoteVer.ForeColor = $colGreen
            $btnUpdate.BackColor = $colPanelAlt
            $btnUpdate.ForeColor = $colText
            Set-Status "Готово! Установлена версия $ver. Нажмите «ИГРАТЬ В ХОГВАРТС 1:1»." $colGreen
            Add-Log "Обновление $ver завершено!"
        } catch {
            Write-ErrorLog $_.ToString()
            Add-Log "ОШИБКА обновления: $($_.Exception.Message)"
            Set-Status "Ошибка: $($_.Exception.Message)" $colRed
            [System.Windows.Forms.MessageBox]::Show($_.Exception.Message, "Ошибка обновления", "OK", "Error") | Out-Null
        } finally {
            [void](Refresh-EnvUi)
            Set-ButtonsEnabled $true
        }
    }

    function Do-Play() {
        Save-UiSettings
        $e = Refresh-EnvUi
        if (-not $e.Ok) {
            [System.Windows.Forms.MessageBox]::Show(($e.Errors -join "`r`n`r`n"), "Не хватает компонентов", "OK", "Warning") | Out-Null
            return
        }
        if (-not ((Test-BundleLocal "core_update") -and (Test-BundleLocal "thirdparty_mods"))) {
            [System.Windows.Forms.MessageBox]::Show("Сначала нажмите «Установить / Обновить с GitHub».", "Сборка не установлена", "OK", "Warning") | Out-Null
            return
        }
        try {
            $ramNum = [int](($cmbRam.SelectedItem.ToString().Split(" "))[0])
            Prepare-GameOptions ([bool]$chkShaders.Checked) ($cmbShader.SelectedItem.ToString())
            $launchArgs = Build-LaunchArgs $e $ramNum $txtPlayer.Text ([bool]$chkQuick.Checked)
            $argLine = ($launchArgs | ForEach-Object { Quote-Arg $_ }) -join " "
            if (-not (Test-Path -LiteralPath $LogDir)) { New-Item -ItemType Directory -Path $LogDir -Force | Out-Null }
            $logOut = Join-Path $LogDir "client_stdout.log"
            $logErr = Join-Path $LogDir "client_stderr.log"
            Add-Log "Запуск Minecraft Forge 1.20.1 ($($e.ForgeName), RAM=${ramNum} GB, шейдеры=$($chkShaders.Checked))..."
            Set-Status "Запуск Minecraft Forge 1.20.1..." $colGreen
            $proc = Start-Process -FilePath $e.Java -ArgumentList $argLine -WorkingDirectory $GameDir -WindowStyle Hidden -RedirectStandardOutput $logOut -RedirectStandardError $logErr -PassThru
            for ($i = 0; $i -lt 25; $i++) {
                Start-Sleep -Milliseconds 100
                [System.Windows.Forms.Application]::DoEvents()
                if ($proc.HasExited) { break }
            }
            if ($proc.HasExited) {
                $errTxt = if (Test-Path $logErr) { Get-Content $logErr -Raw -ErrorAction SilentlyContinue } else { "" }
                $outTxt = if (Test-Path $logOut) { Get-Content $logOut -Raw -ErrorAction SilentlyContinue } else { "" }
                $tail = (($errTxt + "`r`n" + $outTxt).Trim())
                if ($tail.Length -gt 1200) { $tail = $tail.Substring(0, 1200) }
                Add-Log "ОШИБКА: процесс Java завершился (код $($proc.ExitCode)):`r`n$tail"
                Set-Status "Minecraft не запустился (код $($proc.ExitCode)). См. лог ниже." $colRed
                [System.Windows.Forms.MessageBox]::Show("Minecraft завершился сразу (код $($proc.ExitCode)):`r`n`r`n$tail", "Ошибка запуска Minecraft", "OK", "Error") | Out-Null
            } else {
                Add-Log "Клиент успешно запущен (PID=$($proc.Id))! Через 10–30 сек появится окно Minecraft."
            }
        } catch {
            Write-ErrorLog $_.ToString()
            Add-Log "ОШИБКА запуска: $($_.Exception.Message)"
            [System.Windows.Forms.MessageBox]::Show($_.Exception.Message, "Ошибка запуска", "OK", "Error") | Out-Null
        }
    }

    $btnBrowseMc.Add_Click({
        $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
        $dlg.Description = "Выберите папку .minecraft"
        $dlg.SelectedPath = $txtMcDir.Text
        if ($dlg.ShowDialog() -eq "OK") {
            $txtMcDir.Text = $dlg.SelectedPath
            Save-UiSettings
            [void](Refresh-EnvUi)
        }
    })
    $btnCheck.Add_Click({ Do-CheckUpdates })
    $btnUpdate.Add_Click({ Do-InstallUpdate })
    $btnPlay.Add_Click({ Do-Play })
    $btnOpenWorld.Add_Click({
        $sp = Join-Path $GameDir "saves"
        if (-not (Test-Path -LiteralPath $sp)) { New-Item -ItemType Directory -Path $sp -Force | Out-Null }
        Start-Process "explorer.exe" $sp
    })
    $btnOpenGh.Add_Click({ Start-Process $ReleasesUrl })

    [void](Refresh-EnvUi)
    Add-Log "Мини-лаунчер Hogwarts 1:1 запущен (нативный режим, Python не требуется)."
    Add-Log "Источник обновлений: $RepoUrl"

    if ($TestGui) {
        $form.CreateControl()
        Write-Output "NATIVE WINFORMS GUI CREATED OK! controls=$($form.Controls.Count) title=$($form.Text)"
        $form.Dispose()
        exit 0
    }

    $form.Add_Shown({
        [System.Windows.Forms.Application]::DoEvents()
        Do-CheckUpdates
    })
    [void]$form.ShowDialog()
    exit 0
} catch {
    $errText = $_.ToString()
    Write-ErrorLog $errText
    Write-Output "FATAL: $errText"
    if (-not $CheckOnly -and -not $DryRun -and -not $TestGui) {
        [System.Windows.Forms.MessageBox]::Show($errText, "Ошибка лаунчера Hogwarts 1:1", "OK", "Error") | Out-Null
    }
    exit 1
}
