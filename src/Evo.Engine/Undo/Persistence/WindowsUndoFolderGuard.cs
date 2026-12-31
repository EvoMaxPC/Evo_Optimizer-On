using System.Security.AccessControl;
using System.Security.Principal;

namespace Evo.Engine.Undo.Persistence;

/// <summary>
/// Guarda de la carpeta del diario en Windows. La carpeta vive en
/// <c>%ProgramData%\Evo\undo</c> y solo puede modificarla Administradores y
/// SYSTEM: la herencia se corta, el propietario es Administradores y se
/// verifica que ningún otro principal tenga permisos de escritura.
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

        try
        {
            var info = Directory.CreateDirectory(directory);
            var security = new DirectorySecurity();
            security.SetOwner(AdminsSid);
            security.SetAccessRuleProtection(isProtected: true, preserveInheritance: false);
            var inherit = InheritanceFlags.ContainerInherit | InheritanceFlags.ObjectInherit;
            security.AddAccessRule(new FileSystemAccessRule(SystemSid, FileSystemRights.FullControl, inherit, PropagationFlags.None, AccessControlType.Allow));
            security.AddAccessRule(new FileSystemAccessRule(AdminsSid, FileSystemRights.FullControl, inherit, PropagationFlags.None, AccessControlType.Allow));
            info.SetAccessControl(security);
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

        if (!security.AreAccessRulesProtected)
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
