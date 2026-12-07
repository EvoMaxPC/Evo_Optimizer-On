namespace Evo.Core.System;

/// <summary>Acceso sincrónico a la entrada de arranque BCD {current}.</summary>
public interface IBcdAccessor
{
    string? GetValue(string element);

    void SetValue(string element, string value);

    void DeleteValue(string element);
}
