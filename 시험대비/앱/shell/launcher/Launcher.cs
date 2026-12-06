using System;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;

static class Launcher
{
	[STAThread]
	static void Main()
	{
		string dir = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "시험대비", "앱");
		string exe = Path.Combine(dir, "자료구조 시험대비.exe");
		if (!File.Exists(exe))
		{
			MessageBox.Show("앱 파일 없음", "자료구조 시험대비", MessageBoxButtons.OK, MessageBoxIcon.Error);
			return;
		}
		Process.Start(new ProcessStartInfo(exe) { WorkingDirectory = dir, UseShellExecute = true });
	}
}
