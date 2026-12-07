using Evo.Windows;
using Xunit;

namespace Evo.Windows.Tests;

public class WindowsBcdAccessorTests
{
    private const string SampleOutput = """
        Windows Boot Loader
        -------------------
        identifier              {current}
        device                  partition=C:
        path                    \\Windows\\system32\\winload.exe
        description             Windows 11
        locale                  en-US
        inherit                 {bootloadersettings}
        recoverysequence        {xxxx}
        displaymessageoverride  Recovery
        recoveryenabled         Yes
        isolatedcontext         Yes
        allowedinmemorysettings 0x15000075
        osdevice                partition=C:
        systemroot              \\Windows
        resumeobject            {yyyy}
        nx                      OptIn
        bootmenupolicy          Standard
        safeboot                minimal
        safebootalternateshell     yes
        """;

    [Fact]
    public void Leer_ValorPresente_DevuelveElValor()
    {
        var calls = new List<IReadOnlyList<string>>();
        var accessor = new WindowsBcdAccessor(args =>
        {
            calls.Add(args);
            return new BcdProcessResult(0, SampleOutput);
        });

        var v1 = accessor.GetValue("safeboot");
        var v2 = accessor.GetValue("safebootalternateshell");

        Assert.Equal("minimal", v1);
        Assert.Equal("yes", v2);
        Assert.Equal(2, calls.Count);
        Assert.Equal(new[] { "/enum", "{current}" }, calls[0]);
        Assert.Equal(new[] { "/enum", "{current}" }, calls[1]);
    }

    [Fact]
    public void Leer_ValorAusente_DevuelveNulo()
    {
        var accessor = new WindowsBcdAccessor(_ => new BcdProcessResult(0, "identifier {current}\ndevice partition=C:"));
        var v = accessor.GetValue("safeboot");
        Assert.Null(v);
    }

    [Fact]
    public void Escribir_UsaLosArgumentosExactos()
    {
        IReadOnlyList<string>? captured = null;
        var accessor = new WindowsBcdAccessor(args =>
        {
            captured = args;
            return new BcdProcessResult(0, "");
        });

        accessor.SetValue("safeboot", "minimal");

        Assert.NotNull(captured);
        Assert.Equal(new[] { "/set", "{current}", "safeboot", "minimal" }, captured);
    }

    [Fact]
    public void Borrar_UsaLosArgumentosExactos()
    {
        IReadOnlyList<string>? captured = null;
        var accessor = new WindowsBcdAccessor(args =>
        {
            captured = args;
            return new BcdProcessResult(0, "");
        });

        accessor.DeleteValue("safeboot");

        Assert.NotNull(captured);
        Assert.Equal(new[] { "/deletevalue", "{current}", "safeboot" }, captured);
    }

    [Fact]
    public void CodigoDeSalidaDistintoDeCero_Lanza()
    {
        var accessor = new WindowsBcdAccessor(_ => new BcdProcessResult(1, "error"));

        Assert.Throws<InvalidOperationException>(() => accessor.GetValue("safeboot"));
        Assert.Throws<InvalidOperationException>(() => accessor.SetValue("safeboot", "minimal"));
        Assert.Throws<InvalidOperationException>(() => accessor.DeleteValue("safeboot"));
    }

    [Fact]
    public void ElementoNoPermitido_NoEjecutaNada()
    {
        var invoked = false;
        var accessor = new WindowsBcdAccessor(_ =>
        {
            invoked = true;
            return new BcdProcessResult(0, "");
        });

        Assert.Throws<ArgumentException>(() => accessor.GetValue("invalid"));
        Assert.False(invoked);
        Assert.Throws<ArgumentException>(() => accessor.SetValue("invalid", "minimal"));
        Assert.False(invoked);
        Assert.Throws<ArgumentException>(() => accessor.SetValue("safeboot", "invalid"));
        Assert.False(invoked);
        Assert.Throws<ArgumentException>(() => accessor.DeleteValue("invalid"));
        Assert.False(invoked);
    }
}
