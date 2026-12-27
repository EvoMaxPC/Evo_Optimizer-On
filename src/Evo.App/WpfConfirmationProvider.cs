using Evo.Core.Confirmation;
using Evo.Core.Enums;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Controls;

namespace Evo.App;

/// <summary>Proveedor de confirmación para WPF con diálogo real.</summary>
/// <remarks>
/// Muestra un <see cref="System.Windows.MessageBox"/> con el nombre de la
/// capacidad, el riesgo y el resumen de acciones. Soporta los cuatro niveles:
/// <see cref="ConfirmationType.SimpleClick"/> (Sí/No),
/// <see cref="ConfirmationType.Summary"/> (detalle expandido),
/// <see cref="ConfirmationType.SummaryAndRestorePoint"/> (informa sobre punto de restauración)
/// y <see cref="ConfirmationType.TypeOperationName"/> (el usuario debe escribir el id exacto).
/// Las capacidades <see cref="ConfirmationType.None"/> nunca llegan aquí.
/// </remarks>
public sealed class WpfConfirmationProvider : IConfirmationProvider
{
    public Task<ConfirmationResponse> ConfirmAsync(
        ConfirmationRequest request,
        CancellationToken cancellationToken = default)
    {
        var dispatcher = Application.Current?.Dispatcher;
        if (dispatcher != null && !dispatcher.CheckAccess())
        {
            return dispatcher.InvokeAsync(() => ShowDialog(request), System.Windows.Threading.DispatcherPriority.Normal, cancellationToken).Task;
        }

        return Task.FromResult(ShowDialog(request));
    }

    private static ConfirmationResponse ShowDialog(ConfirmationRequest request)
    {
        // TypeOperationName requiere que el usuario escriba el id exacto (fail-closed para Critical)
        if (request.Type == ConfirmationType.TypeOperationName)
            return ShowTypeOperationNameDialog(request);

        var mensaje = BuildMessage(request);
        var caption = $"Confirmar: {request.CapabilityName}";

        // Summary y SummaryAndRestorePoint usan el mismo flujo Yes/No pero con mensaje más detallado
        // (el punto de restauración se informa en el texto cuando corresponde).
        var resultado = MessageBox.Show(
            mensaje,
            caption,
            MessageBoxButton.YesNo,
            request.Risk >= RiskLevel.High ? MessageBoxImage.Warning : MessageBoxImage.Question);

        return resultado == MessageBoxResult.Yes
            ? ConfirmationResponse.Approve()
            : ConfirmationResponse.Reject("el usuario rechazó la operación");
    }

    private static ConfirmationResponse ShowTypeOperationNameDialog(ConfirmationRequest request)
    {
        var window = new Window
        {
            Title = $"Confirmar operación crítica: {request.CapabilityName}",
            Width = 520,
            Height = 340,
            WindowStartupLocation = WindowStartupLocation.CenterOwner,
            ResizeMode = ResizeMode.NoResize,
            ShowInTaskbar = false,
        };

        var panel = new StackPanel { Margin = new Thickness(16) };

        var info = new TextBlock
        {
            TextWrapping = TextWrapping.Wrap,
            Text = BuildMessage(request) + "\n\nPara confirmar, escriba exactamente:\n" + request.RequiredText,
            Margin = new Thickness(0, 0, 0, 12),
        };

        var input = new TextBox
        {
            Margin = new Thickness(0, 0, 0, 12),
        };

        var hint = new TextBlock
        {
            Foreground = System.Windows.Media.Brushes.Gray,
            FontSize = 11,
            Text = $"Debe coincidir exactamente con '{request.RequiredText}'",
        };

        var buttons = new StackPanel { Orientation = Orientation.Horizontal, HorizontalAlignment = HorizontalAlignment.Right, Margin = new Thickness(0, 12, 0, 0) };
        var ok = new Button { Content = "Confirmar", Width = 90, Margin = new Thickness(0, 0, 8, 0), IsDefault = true };
        var cancel = new Button { Content = "Cancelar", Width = 90, IsCancel = true };

        ConfirmationResponse? result = null;
        ok.Click += (_, _) =>
        {
            result = new ConfirmationResponse { Approved = true, TypedText = input.Text };
            window.Close();
        };
        cancel.Click += (_, _) =>
        {
            result = ConfirmationResponse.Reject("el usuario canceló la confirmación crítica");
            window.Close();
        };

        buttons.Children.Add(ok);
        buttons.Children.Add(cancel);
        panel.Children.Add(info);
        panel.Children.Add(input);
        panel.Children.Add(hint);
        panel.Children.Add(buttons);
        window.Content = panel;
        window.ShowDialog();
        return result ?? ConfirmationResponse.Reject("confirmación crítica cancelada");
    }

    private static string BuildMessage(ConfirmationRequest request)
    {
        var mensaje = new StringBuilder();
        mensaje.AppendLine($"¿Desea aplicar '{request.CapabilityName}'?");
        mensaje.AppendLine($"Riesgo: {request.Risk}");
        mensaje.AppendLine($"Tipo de confirmación: {request.Type}");
        if (request.RestorePointAvailable)
            mensaje.AppendLine("Punto de restauración: disponible (se creará antes de aplicar).");
        else if (ConfirmationLadder.RequiresRestorePoint(request.Type))
            mensaje.AppendLine("Punto de restauración: no disponible — la operación se abortará si se exige.");
        if (request.Summary is not null)
        {
            mensaje.AppendLine();
            foreach (var linea in request.Summary)
                mensaje.AppendLine($"- {linea}");
        }
        return mensaje.ToString();
    }
}
