using System;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;

// 저장소 최상위에 두는 실행 파일. 자기와 같은 이름의 앱을 시험대비\앱 폴더에서 찾아 실행한다.
static class Launcher
{
	[STAThread]
	static void Main()
	{
		string name = Path.GetFileName(Process.GetCurrentProcess().MainModule.FileName);
		string dir = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "시험대비", "앱");
		string exe = Path.Combine(dir, name);
		if (!File.Exists(exe))
		{
			MessageBox.Show("앱 파일 없음\n" + exe, Path.GetFileNameWithoutExtension(name), MessageBoxButtons.OK, MessageBoxIcon.Error);
			return;
		}
		Process.Start(new ProcessStartInfo(exe) { WorkingDirectory = dir, UseShellExecute = true });
	}
}
