using Evo.Core.System;

namespace Evo.Testing;

public sealed class FakeBcdAccessor : IBcdAccessor
{
    private readonly Dictionary<string, string> _values = new(StringComparer.OrdinalIgnoreCase);

    public int MutationCount { get; private set; }

    public List<string> Log { get; } = [];

    public bool ThrowOnSet { get; set; }

    public FakeBcdAccessor Seed(string element, string value)
    {
        _values[element] = value;
        return this;
    }

    public string? GetValue(string element)
    {
        Log.Add($"Get:{element}");
        _values.TryGetValue(element, out var v);
        return v;
    }

    public void SetValue(string element, string value)
    {
        Log.Add($"Set:{element}={value}");
        if (ThrowOnSet)
            throw new InvalidOperationException("Fallo al escribir BCD.");
        _values[element] = value;
        MutationCount++;
    }

    public void DeleteValue(string element)
    {
        Log.Add($"Delete:{element}");
        _values.Remove(element);
        MutationCount++;
    }
}
