namespace Evo.Core.Actions;

/// <summary>Par ejecutable/argumentos que el producto permite ejecutar.</summary>
public sealed record CommandSpec
{
    public CommandSpec(string fileName, IReadOnlyList<string> arguments)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(fileName);
        ArgumentNullException.ThrowIfNull(arguments);
        FileName = fileName;
        Arguments = Array.AsReadOnly(arguments.ToArray());
    }

    public string FileName { get; }

    public IReadOnlyList<string> Arguments { get; }
}

/// <summary>
/// Lista permitida compilada en el código. El nombre del ejecutable se compara
/// sin distinguir mayúsculas; los argumentos se comparan exactamente y en orden.
/// </summary>
public sealed class CommandAllowlist
{
    private readonly CommandSpec[] _commands;

    public CommandAllowlist(IEnumerable<CommandSpec> commands)
    {
        ArgumentNullException.ThrowIfNull(commands);
        _commands = commands.Select(command => command is null
                ? throw new ArgumentException("La lista contiene un comando nulo.", nameof(commands))
                : new CommandSpec(command.FileName, command.Arguments))
            .ToArray();
    }

    /// <summary>Comandos de las capacidades Implemented del catálogo EVO.</summary>
    public static CommandAllowlist Default { get; } = new(
    [
        new("cmd.exe", ["/c", "del", "/f", "/s", "/q", @"%TEMP%\*"]),
        new("cmd.exe", ["/c", "del", "/f", "/s", "/q", @"%SystemRoot%\Temp\*"]),
        new("cleanmgr.exe", ["/sagerun:64"]),
        new("dism.exe", ["/Online", "/Cleanup-Image", "/StartComponentCleanup"]),
        new("cmd.exe", ["/c", "del", "/f", "/q", @"%SystemRoot%\MEMORY.DMP"]),
        new("cmd.exe", ["/c", "del", "/f", "/s", "/q", @"%SystemRoot%\Minidump\*"]),
        new("powershell.exe", ["-NoProfile", "-NonInteractive", "-Command", "$f=@('Microsoft.BingNews','Microsoft.BingWeather','Microsoft.ZuneMusic','Microsoft.ZuneVideo','Microsoft.MicrosoftSolitaireCollection','Microsoft.Getstarted','Microsoft.MicrosoftOfficeHub','MicrosoftCorporationII.QuickAssist','Clipchamp.Clipchamp','SpotifyAB.SpotifyMusic','Disney.37853FC22B2CE','Microsoft.MixedReality.Portal','Microsoft.Windows.DevHome');foreach($n in $f){Get-AppxPackage -AllUsers -Name $n | Remove-AppxPackage -AllUsers -ErrorAction SilentlyContinue;Get-AppxProvisionedPackage -Online | Where-Object DisplayName -like $n | Remove-AppxProvisionedPackage -Online -ErrorAction SilentlyContinue}"]),
        new("powershell.exe", ["-NoProfile", "-NonInteractive", "-Command", "$f=@('Microsoft.549981C3F5F10');foreach($n in $f){Get-AppxPackage -AllUsers -Name $n | Remove-AppxPackage -AllUsers -ErrorAction SilentlyContinue;Get-AppxProvisionedPackage -Online | Where-Object DisplayName -like $n | Remove-AppxProvisionedPackage -Online -ErrorAction SilentlyContinue}"]),
        new("cmd.exe", ["/c", @"%SystemRoot%\System32\OneDriveSetup.exe", "/uninstall"]),
        new("powershell.exe", ["-NoProfile", "-NonInteractive", "-Command", "$f=@('Microsoft.WindowsFeedbackHub','Microsoft.GetHelp');foreach($n in $f){Get-AppxPackage -AllUsers -Name $n | Remove-AppxPackage -AllUsers -ErrorAction SilentlyContinue;Get-AppxProvisionedPackage -Online | Where-Object DisplayName -like $n | Remove-AppxProvisionedPackage -Online -ErrorAction SilentlyContinue}"]),
        new("taskkill.exe", ["/f", "/im", "explorer.exe"]),
        new("sfc.exe", ["/scannow"]),
        new("dism.exe", ["/online", "/cleanup-image", "/restorehealth"]),
        new("chkdsk.exe", ["/scan", "/perf"]),
        new("netsh.exe", ["winsock", "reset"]),
        new("netsh.exe", ["int", "ip", "reset"]),
        new("wsreset.exe", ["-i"]),
        new("w32tm.exe", ["/config", "/update", "/manualpeerlist:pool.ntp.org,0x8", "/syncfromflags:MANUAL"]),
        new("w32tm.exe", ["/resync"]),
        new("netsh.exe", ["advfirewall", "firewall", "set", "rule", "group=Remote Assistance", "new", "enable=no"]),
        new("dism.exe", ["/Online", "/Cleanup-Image", "/StartComponentCleanup", "/ResetBase"]),
        new("icacls.exe", ["%LocalAppData%\\Packages\\Microsoft.WindowsStore_8wekyb3d8bbwe\\LocalState\\store.db", "/deny", "*S-1-1-0:F"]),
        new("powershell.exe", ["-NoProfile", "-NonInteractive", "-Command", "$b='HKCU:\\Software\\Classes\\Local Settings\\Software\\Microsoft\\Windows\\Shell';foreach($k in @('Bags','BagMRU')){if(Test-Path \"$b\\$k\"){Remove-Item \"$b\\$k\" -Recurse -Force}}"]),
        new("powershell.exe", ["-NoProfile", "-NonInteractive", "-Command", "$d=Join-Path ${env:ProgramFiles(x86)} 'Microsoft\\Edge\\Application';$s=Get-ChildItem $d -Recurse -Filter setup.exe -ErrorAction SilentlyContinue | Select-Object -First 1;if($s){& $s.FullName --uninstall --force-uninstall --system-level}else{Get-AppxPackage -AllUsers *MicrosoftEdge* | Remove-AppxPackage -AllUsers}"]),
        new("powershell.exe", ["-NoProfile", "-NonInteractive", "-Command", "$p=Join-Path $env:SystemRoot 'Installer\\Razer';if(Test-Path $p){Remove-Item \"$p\\*\" -Recurse -Force -ErrorAction SilentlyContinue}"]),
        new("powershell.exe", ["-NoProfile", "-NonInteractive", "-Command", "Get-AppxPackage -AllUsers *Copilot* | Remove-AppxPackage -AllUsers -ErrorAction SilentlyContinue"]),
        new("powershell.exe", ["-NoProfile", "-NonInteractive", "-Command", "Import-Module (Join-Path $env:ProgramFiles 'AtlasModules\\Atlas.Shell\\Atlas.Shell.psd1') -Force;Set-AtlasStartLayout"]),
        new("powershell.exe", ["-NoProfile", "-NonInteractive", "-Command", "Stop-Process -Name logi_download_assistant -Force -ErrorAction SilentlyContinue;$pf=if($env:ProgramW6432){$env:ProgramW6432}else{$env:ProgramFiles};$p=Join-Path $pf 'LogiDownloadAssistant';if(Test-Path $p){Remove-Item \"$p\\*\" -Recurse -Force -ErrorAction SilentlyContinue}else{New-Item -Path $p -ItemType Directory -Force | Out-Null};icacls $p /deny *S-1-1-0:(OI)(CI)(W)"]),
        new("powershell.exe", ["-NoProfile", "-NonInteractive", "-Command", "$h=Invoke-RestMethod -Uri 'https://github.com/Ruddernation-Designs/Adobe-URL-Block-List/raw/refs/heads/master/hosts';Add-Content -Path (Join-Path $env:SystemRoot 'System32\\drivers\\etc\\hosts') -Value $h;ipconfig /flushdns | Out-Null"]),
    ]);

    public IReadOnlyList<CommandSpec> Commands => _commands
        .Select(command => new CommandSpec(command.FileName, command.Arguments))
        .ToArray();

    public bool IsAllowed(string fileName, IReadOnlyList<string> arguments)
    {
        if (string.IsNullOrWhiteSpace(fileName) || arguments is null)
            return false;

        return _commands.Any(command =>
            string.Equals(command.FileName, fileName, StringComparison.OrdinalIgnoreCase)
            && command.Arguments.SequenceEqual(arguments, StringComparer.Ordinal));
    }
}
// trigger CI
