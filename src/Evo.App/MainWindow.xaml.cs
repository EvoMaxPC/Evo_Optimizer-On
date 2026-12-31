using System.Threading;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Controls;
using Evo.Core.Actions;
using Evo.Core.System;
using Evo.Engine.Undo.Persistence;
using Evo.Windows;

namespace Evo.App;

/// <summary>Ventana principal. Conecta la vista con MainViewModel.</summary>
public partial class MainWindow : Window
{
    private readonly MainViewModel _viewModel;
    private CancellationTokenSource? _cts;

    public MainWindow()
    {
        InitializeComponent();

        // En producción usamos los accesorios reales de Windows.
        // El manifiesto de la aplicación declara requireAdministrator para
        // capacidades con privilegio Admin (desviación documentada).
        var environment = new WindowsSystemEnvironment();
        var registry = new WindowsRegistryAccessor();
        var confirmations = new WpfConfirmationProvider();
        // Producción: servicio real de punto de restauración con backend WMI.
        var restorePoints = new WindowsRestorePointService();
        var commands = new ProcessCommandRunner(CommandAllowlist.Default);

        // P29-01: el diario de deshacer vive en %ProgramData%\Evo\undo (solo admin/SYSTEM).
        var undoGuard = new WindowsUndoFolderGuard();
        var undoStore = new FileUndoJournalStore(WindowsUndoFolderGuard.DefaultDirectory, undoGuard);

        _viewModel = MainViewModel.Create(environment, registry, confirmations, restorePoints, commands, new WindowsBcdAccessor(), new WindowsShellAccessor(), undoStore);

        DataContext = _viewModel;

        StatusText.Text = _viewModel.IsWindowsCompatible
            ? "Windows compatible — se pueden aplicar capacidades."
            : _viewModel.CompatibilityMessage;
        CompatibilityIndicator.Fill = _viewModel.IsWindowsCompatible
            ? System.Windows.Media.Brushes.MediumSeaGreen
            : System.Windows.Media.Brushes.IndianRed;
        CompatibilityStatusBorder.Background = _viewModel.IsWindowsCompatible
            ? new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(16, 43, 37))
            : new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(48, 25, 31));
        CompatibilityStatusBorder.BorderBrush = _viewModel.IsWindowsCompatible
            ? new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(36, 93, 74))
            : new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(111, 53, 64));
        SystemDetectionIndicator.Fill = _viewModel.IsWindowsCompatible
            ? System.Windows.Media.Brushes.MediumSeaGreen
            : System.Windows.Media.Brushes.IndianRed;
        SystemDetectionBorder.Background = CompatibilityStatusBorder.Background;
        SystemDetectionBorder.BorderBrush = CompatibilityStatusBorder.BorderBrush;
        SystemDetectionText.Text = _viewModel.IsWindowsCompatible
            ? "COMPATIBILIDAD CONFIRMADA"
            : "COMPATIBILIDAD NO CONFIRMADA";
        SystemDetectionText.Foreground = _viewModel.IsWindowsCompatible
            ? new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(139, 224, 185))
            : new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(255, 173, 180));
        UndoSavedButton.IsEnabled = _viewModel.IsWindowsCompatible;
        ResultsPlaceholder.Visibility = _viewModel.HasResults ? Visibility.Collapsed : Visibility.Visible;
        BuildText.Text = $"Build {_viewModel.CurrentBuild}  UBR {_viewModel.UBR}";
        EditionText.Text = $"Edición: {_viewModel.EditionID}  Tipo: {_viewModel.InstallationType}";

        SectionsList.ItemsSource = _viewModel.Sections;
        Closing += OnClosing;
    }

    private async void Simulate_Click(object sender, RoutedEventArgs e)
    {
        if (sender is Button button && button.DataContext is CapabilityViewModel capability)
        {
            _cts = new CancellationTokenSource();
            SetBusy(true);
            try
            {
                await _viewModel.SimulateAsync(capability, _cts.Token);
                RefreshResults();
            }
            catch (System.Exception ex)
            {
                ShowError(ex);
            }
            finally
            {
                SetBusy(false);
                _cts?.Dispose();
                _cts = null;
            }
        }
    }

    private async void Apply_Click(object sender, RoutedEventArgs e)
    {
        if (sender is Button button && button.DataContext is CapabilityViewModel capability)
        {
            _cts = new CancellationTokenSource();
            SetBusy(true);
            try
            {
                await _viewModel.ApplyAsync(capability, _cts.Token);
                RefreshResults();
            }
            catch (System.Exception ex)
            {
                ShowError(ex);
            }
            finally
            {
                SetBusy(false);
                _cts?.Dispose();
                _cts = null;
            }
        }
    }

    private async void UndoSaved_Click(object sender, RoutedEventArgs e)
    {
        _cts = new CancellationTokenSource();
        SetBusy(true);
        try
        {
            await _viewModel.UndoSavedSessionsAsync(_cts.Token);
            RefreshResults();
        }
        catch (System.Exception ex)
        {
            ShowError(ex);
        }
        finally
        {
            SetBusy(false);
            _cts?.Dispose();
            _cts = null;
        }
    }

    private async void Undo_Click(object sender, RoutedEventArgs e)
    {
        if (sender is Button button && button.DataContext is CapabilityViewModel capability)
        {
            _cts = new CancellationTokenSource();
            SetBusy(true);
            try
            {
                await _viewModel.UndoAsync(capability.Id, _cts.Token);
                RefreshResults();
            }
            catch (System.Exception ex)
            {
                ShowError(ex);
            }
            finally
            {
                SetBusy(false);
                _cts?.Dispose();
                _cts = null;
            }
        }
    }

    private void Cancel_Click(object sender, RoutedEventArgs e)
    {
        _cts?.Cancel();
    }

    private void SetBusy(bool busy)
    {
        SectionsList.IsEnabled = !busy;
        UndoSavedButton.IsEnabled = !busy && _viewModel.IsWindowsCompatible;
        BusyBar.Visibility = busy ? Visibility.Visible : Visibility.Collapsed;
        CancelButton.IsEnabled = busy;
    }

    private void OnClosing(object? sender, System.ComponentModel.CancelEventArgs e)
    {
        if (_viewModel.IsBusy)
        {
            e.Cancel = true;
            MessageBox.Show("Hay una operación en curso; esperá a que termine antes de cerrar.", "Operación en curso", MessageBoxButton.OK, MessageBoxImage.Warning);
        }
    }

    private void RefreshResults()
    {
        ResultsText.Text = _viewModel.ResultsText;
        ResultsPlaceholder.Visibility = _viewModel.HasResults ? Visibility.Collapsed : Visibility.Visible;
    }

    private void ShowError(System.Exception exception)
    {
        ResultsText.Text = exception.Message;
        ResultsPlaceholder.Visibility = Visibility.Collapsed;
    }
}
