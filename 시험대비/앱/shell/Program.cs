using System;
using System.Drawing;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

namespace DsStudy
{
	static class Program
	{
		[STAThread]
		static void Main()
		{
			Application.EnableVisualStyles();
			Application.SetCompatibleTextRenderingDefault(false);
			Application.Run(new MainForm());
		}
	}

	class MainForm : Form
	{
		readonly WebView2 web = new WebView2();
		readonly string dataDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "DsStudy");
		string BoundsFile => Path.Combine(dataDir, "window.txt");
		FormWindowState lastState = FormWindowState.Normal;
		bool fullscreen;

		[DllImport("dwmapi.dll")]
		static extern int DwmSetWindowAttribute(IntPtr hwnd, int attr, ref int value, int size);

		public MainForm()
		{
			Text = "자료구조 시험대비";
			MinimumSize = new Size(900, 620);
			StartPosition = FormStartPosition.CenterScreen;
			Size = new Size(1280, 840);
			bool dark = SystemDark();
			BackColor = dark ? Color.FromArgb(19, 20, 24) : Color.FromArgb(240, 242, 246);
			try { Icon = new Icon(typeof(MainForm).Assembly.GetManifestResourceStream("app.ico")); } catch { }
			web.Dock = DockStyle.Fill;
			web.DefaultBackgroundColor = BackColor;
			Controls.Add(web);
			LoadBounds();
			Load += async (s, e) => await Init();
			FormClosing += (s, e) => SaveBounds();
		}

		static bool SystemDark()
		{
			try
			{
				using (var k = Microsoft.Win32.Registry.CurrentUser.OpenSubKey(@"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"))
					return k != null && (int)(k.GetValue("AppsUseLightTheme", 1)) == 0;
			}
			catch { return false; }
		}

		protected override void OnHandleCreated(EventArgs e)
		{
			base.OnHandleCreated(e);
			int v = SystemDark() ? 1 : 0;
			DwmSetWindowAttribute(Handle, 20, ref v, sizeof(int));
		}

		async System.Threading.Tasks.Task Init()
		{
			string webDir = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "web");
			if (!File.Exists(Path.Combine(webDir, "index.html")))
			{
				MessageBox.Show(this, "web 폴더 없음", Text, MessageBoxButtons.OK, MessageBoxIcon.Error);
				Close();
				return;
			}
			try
			{
				Directory.CreateDirectory(dataDir);
				var env = await CoreWebView2Environment.CreateAsync(null, Path.Combine(dataDir, "WebView2"));
				await web.EnsureCoreWebView2Async(env);
			}
			catch (WebView2RuntimeNotFoundException)
			{
				if (MessageBox.Show(this, "WebView2 런타임 필요", Text, MessageBoxButtons.OKCancel, MessageBoxIcon.Warning) == DialogResult.OK)
					System.Diagnostics.Process.Start("https://go.microsoft.com/fwlink/p/?LinkId=2124703");
				Close();
				return;
			}
			var cw = web.CoreWebView2;
			cw.Settings.AreDefaultContextMenusEnabled = false;
			cw.Settings.AreDevToolsEnabled = false;
			cw.Settings.IsStatusBarEnabled = false;
			cw.Settings.IsZoomControlEnabled = false;
			cw.Settings.AreBrowserAcceleratorKeysEnabled = false;
			cw.Settings.IsPasswordAutosaveEnabled = false;
			cw.Settings.IsGeneralAutofillEnabled = false;
			cw.SetVirtualHostNameToFolderMapping("app.local", webDir, CoreWebView2HostResourceAccessKind.Allow);
			cw.NewWindowRequested += (s, e) => e.Handled = true;
			cw.WebMessageReceived += (s, e) =>
			{
				string m = e.TryGetWebMessageAsString();
				if (m == "fullscreen") ToggleFullscreen();
			};
			cw.Navigate("https://app.local/index.html");
		}

		void ToggleFullscreen()
		{
			fullscreen = !fullscreen;
			if (fullscreen)
			{
				lastState = WindowState;
				FormBorderStyle = FormBorderStyle.None;
				WindowState = FormWindowState.Normal;
				WindowState = FormWindowState.Maximized;
			}
			else
			{
				FormBorderStyle = FormBorderStyle.Sizable;
				WindowState = lastState;
			}
		}

		void LoadBounds()
		{
			try
			{
				var p = File.ReadAllText(BoundsFile).Split(',');
				var r = new Rectangle(int.Parse(p[0]), int.Parse(p[1]), int.Parse(p[2]), int.Parse(p[3]));
				foreach (var s in Screen.AllScreens)
				{
					if (s.WorkingArea.IntersectsWith(r))
					{
						StartPosition = FormStartPosition.Manual;
						Bounds = r;
						if (p.Length > 4 && p[4] == "1") WindowState = FormWindowState.Maximized;
						break;
					}
				}
			}
			catch { }
		}

		void SaveBounds()
		{
			try
			{
				Directory.CreateDirectory(dataDir);
				var r = WindowState == FormWindowState.Normal && !fullscreen ? Bounds : RestoreBounds;
				bool max = fullscreen ? lastState == FormWindowState.Maximized : WindowState == FormWindowState.Maximized;
				File.WriteAllText(BoundsFile, $"{r.X},{r.Y},{r.Width},{r.Height},{(max ? 1 : 0)}");
			}
			catch { }
		}
	}
}
