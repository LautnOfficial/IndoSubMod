using System;
using System.Diagnostics;
using System.IO;
using Microsoft.Win32;
using System.Windows.Forms;

internal static class Program
{
    [STAThread]
    private static void Main()
    {
        string app = FindApp();
        if (String.IsNullOrEmpty(app))
        {
            MessageBox.Show("IndoSubMod is not installed yet. Run IndoSubModSetup.exe first.", "IndoSubMod Lite", MessageBoxButtons.OK, MessageBoxIcon.Information);
            return;
        }
        try
        {
            Process.Start(new ProcessStartInfo { FileName = app, WorkingDirectory = Path.GetDirectoryName(app), UseShellExecute = true });
        }
        catch (Exception ex)
        {
            MessageBox.Show("Could not start IndoSubMod.\n\n" + ex.Message, "IndoSubMod Lite", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }

    private static string FindApp()
    {
        string here = AppDomain.CurrentDomain.BaseDirectory;
        string candidate = Path.Combine(here, "IndoSubMod.exe");
        if (File.Exists(candidate)) return candidate;
        try
        {
            using (RegistryKey key = Registry.CurrentUser.OpenSubKey("Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\IndoSubMod"))
            {
                string install = key == null ? null : key.GetValue("InstallLocation") as string;
                if (!String.IsNullOrWhiteSpace(install))
                {
                    candidate = Path.Combine(install, "IndoSubMod.exe");
                    if (File.Exists(candidate)) return candidate;
                }
            }
        }
        catch { }
        candidate = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Programs", "IndoSubMod", "IndoSubMod.exe");
        return File.Exists(candidate) ? candidate : null;
    }
}
