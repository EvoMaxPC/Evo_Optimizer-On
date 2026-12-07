namespace Evo.Core.System;

/// <summary>Tabla compilada de entradas BCD permitidas.</summary>
/// <remarks>
/// Evidencia del pin: atlas Scripts/Operations/SafeMode.ps1 líneas 53-65 (lectura con bcdedit /enum {current})
/// y líneas 155-181 (escritura y borrado con /set y /deletevalue).
/// </remarks>
public static class BcdPolicy
{
    public const string Entry = "{current}";

    private static readonly Dictionary<string, HashSet<string>> Allowed = new(StringComparer.OrdinalIgnoreCase)
    {
        ["safeboot"] = new HashSet<string>(StringComparer.OrdinalIgnoreCase) { "minimal", "network" },
        ["safebootalternateshell"] = new HashSet<string>(StringComparer.OrdinalIgnoreCase) { "yes" },
    };

    public static bool IsElementAllowed(string element) =>
        !string.IsNullOrWhiteSpace(element) && Allowed.ContainsKey(element);

    public static bool IsValueAllowed(string element, string value) =>
        !string.IsNullOrWhiteSpace(element) && !string.IsNullOrWhiteSpace(value) &&
        Allowed.TryGetValue(element, out var values) && values.Contains(value);
}
