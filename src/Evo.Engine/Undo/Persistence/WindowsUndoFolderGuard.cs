using System.Security.AccessControl;
using System.Security.Principal;

namespace Evo.Engine.Undo.Persistence;

/// <summary>
/// Guarda de la carpeta del diario en Windows. La carpeta vive en
/// <c>%ProgramData%\Evo\undo</c> y solo puede modificarla Administradores y
/// SYSTEM: la herencia se corta, el propietario es Administradores y se
/// verifica que ningún otro principal tenga permisos de escritura.
///
/// P29-02: la verificación también cubre la carpeta raíz <c>%ProgramData%\Evo</c>
/// (un usuario sin privilegios no puede crearla antes y colocar el diario dentro),
/// rechaza enlaces simbólicos y junctions, y nunca reemplaza una carpeta existente.
/// </summary>
public sealed class WindowsUndoFolderGuard : IUndoFolderGuard
{
    private static readonly SecurityIdentifier SystemSid = new(WellKnownSidType.LocalSystemSid, null);
    private static readonly SecurityIdentifier AdminsSid = new(WellKnownSidType.BuiltinAdministratorsSid, null);

    // Derechos que permiten modificar contenido, metadatos, borrar o cambiar permisos.
    private const FileSystemRights WriteRights =
        FileSystemRights.WriteData
        | FileSystemRights.AppendData
        | FileSystemRights.WriteExtendedAttributes
        | FileSystemRights.WriteAttributes
        | FileSystemRights.CreateFiles
        | FileSystemRights.CreateDirectories
        | FileSystemRights.Delete
        | FileSystemRights.DeleteSubdirectoriesAndFiles
        | FileSystemRights.ChangePermissions
        | FileSystemRights.TakeOwnership;

    private readonly string _trustedRoot;

    /// <summary>Guarda para la instalación real: raíz de confianza <c>%ProgramData%\Evo</c>.</summary>
    public WindowsUndoFolderGuard()
        : this(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.CommonApplicationData), "Evo"))
    {
    }

    /// <summary>Guarda con una raíz de confianza explícita (pruebas y rutas alternativas).</summary>
    public WindowsUndoFolderGuard(string trustedRoot)
    {
        ArgumentException.ThrowIfNullOrEmpty(trustedRoot);
        _trustedRoot = Path.GetFullPath(trustedRoot).TrimEnd(Path.DirectorySeparatorChar);
    }

    /// <summary>Ruta por defecto: <c>%ProgramData%\Evo\undo</c>.</summary>
    public static string DefaultDirectory =>
        Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.CommonApplicationData), "Evo", "undo");

    public void Secure(string directory)
    {
        ArgumentException.ThrowIfNullOrEmpty(directory);
        if (!OperatingSystem.IsWindows())
        {
            throw new UndoStoreException("La carpeta protegida del diario solo se puede crear en Windows.");
        }

        // Las carpetas existentes nunca se reemplazan: se verifican y, si no cumplen, se rechazan.
        var full = Path.GetFullPath(directory).TrimEnd(Path.DirectorySeparatorChar);
        var underRoot = full.StartsWith(_trustedRoot + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase);
        var targets = underRoot ? new[] { _trustedRoot, full } : new[] { full };

        try
        {
            foreach (var target in targets)
            {
                if (Directory.Exists(target))
                {
                    var existing = Verify(target);
                    if (existing.Count > 0)
                    {
                        throw new UndoStoreException(
                            $"Carpeta existente no válida, no se usa '{target}': {string.Join("; ", existing)}");
                    }

                    continue;
                }

                var info = Directory.CreateDirectory(target);
                var security = new DirectorySecurity();
                security.SetOwner(AdminsSid);
                security.SetAccessRuleProtection(isProtected: true, preserveInheritance: false);
                var inherit = InheritanceFlags.ContainerInherit | InheritanceFlags.ObjectInherit;
                security.AddAccessRule(new FileSystemAccessRule(SystemSid, FileSystemRights.FullControl, inherit, PropagationFlags.None, AccessControlType.Allow));
                security.AddAccessRule(new FileSystemAccessRule(AdminsSid, FileSystemRights.FullControl, inherit, PropagationFlags.None, AccessControlType.Allow));
                info.SetAccessControl(security);
            }
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException or System.ComponentModel.Win32Exception)
        {
            throw new UndoStoreException($"No se pudo proteger la carpeta del diario: {ex.Message}", ex);
        }
    }

    public IReadOnlyList<string> Verify(string path)
    {
        ArgumentException.ThrowIfNullOrEmpty(path);
        var problems = new List<string>();
        if (!OperatingSystem.IsWindows())
        {
            problems.Add("la verificación de permisos solo funciona en Windows");
            return problems;
        }

        FileAttributes attributes;
        try
        {
            attributes = File.GetAttributes(path);
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException or System.ComponentModel.Win32Exception)
        {
            problems.Add($"no se pueden leer los atributos: {ex.Message}");
            return problems;
        }

        // P29-02: un enlace simbólico o junction redirige a otro sitio: no se usa nunca.
        if ((attributes & FileAttributes.ReparsePoint) != 0)
        {
            problems.Add("es un enlace simbólico o junction: no se usa");
            return problems;
        }

        // P29-02: el diario depende también de la carpeta raíz %ProgramData%\Evo.
        var full = Path.GetFullPath(path);
        if (full.StartsWith(_trustedRoot + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase)
            && Directory.Exists(_trustedRoot))
        {
            problems.AddRange(Verify(_trustedRoot));
        }

        FileSystemSecurity security;
        try
        {
            security = Directory.Exists(path)
                ? new DirectoryInfo(path).GetAccessControl(AccessControlSections.Access | AccessControlSections.Owner)
                : new FileInfo(path).GetAccessControl(AccessControlSections.Access | AccessControlSections.Owner);
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException or System.ComponentModel.Win32Exception)
        {
            problems.Add($"no se pueden leer los permisos: {ex.Message}");
            return problems;
        }

        var owner = security.GetOwner(typeof(SecurityIdentifier)) as SecurityIdentifier;
        if (owner is null || (!owner.Equals(AdminsSid) && !owner.Equals(SystemSid)))
        {
            problems.Add("el propietario no es Administradores ni SYSTEM");
        }

        // Solo las carpetas deben cortar la herencia. Un archivo creado dentro de la
        // carpeta protegida hereda sus reglas, y eso es correcto.
        if (Directory.Exists(path) && !security.AreAccessRulesProtected)
        {
            problems.Add("la herencia de permisos no está cortada");
        }

        foreach (FileSystemAccessRule rule in security.GetAccessRules(true, true, typeof(SecurityIdentifier)))
        {
            if (rule.AccessControlType != AccessControlType.Allow)
            {
                continue;
            }

            var sid = rule.IdentityReference as SecurityIdentifier;
            var trusted = sid is not null && (sid.Equals(SystemSid) || sid.Equals(AdminsSid));
            if (!trusted && (rule.FileSystemRights & WriteRights) != 0)
            {
                problems.Add($"permiso de escritura para {rule.IdentityReference.Value}");
            }
        }

        return problems;
    }
}
