using System;
using System.Drawing;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

namespace StudyShell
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
		readonly string dataDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), AppConfig.DataFolder);
		string BoundsFile => Path.Combine(dataDir, "window.txt");
		string BackupDir => Path.Combine(dataDir, "backup");
		string BackupFile => Path.Combine(BackupDir, "state.json");
		FormWindowState lastState = FormWindowState.Normal;
		bool fullscreen;

		[DllImport("dwmapi.dll")]
		static extern int DwmSetWindowAttribute(IntPtr hwnd, int attr, ref int value, int size);

		public MainForm()
		{
			Text = AppConfig.Title;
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
			// git pull로 바뀐 화면 파일을 바로 읽도록 디스크 캐시만 비운다. 학습 기록(localStorage)은 그대로 둔다
			try { await cw.Profile.ClearBrowsingDataAsync(CoreWebView2BrowsingDataKinds.DiskCache); } catch { }
			// 백업 파일의 학습 기록을 화면 스크립트보다 먼저 넣어 둔다
			try
			{
				if (File.Exists(BackupFile))
				{
					string b64 = Convert.ToBase64String(File.ReadAllBytes(BackupFile));
					await cw.AddScriptToExecuteOnDocumentCreatedAsync(
						"window.__BACKUP = new TextDecoder().decode(Uint8Array.from(atob('" + b64 + "'), c => c.charCodeAt(0)));");
				}
			}
			catch { }
			cw.SetVirtualHostNameToFolderMapping("app.local", webDir, CoreWebView2HostResourceAccessKind.Allow);
			cw.NewWindowRequested += (s, e) => e.Handled = true;
			cw.WebMessageReceived += (s, e) =>
			{
				string m = e.TryGetWebMessageAsString();
				if (m == null) return;
				if (m == "fullscreen") ToggleFullscreen();
				else if (m == "openBackup") { Directory.CreateDirectory(BackupDir); System.Diagnostics.Process.Start("explorer.exe", "\"" + BackupDir + "\""); }
				else if (m.StartsWith("save:")) WriteBackup(m.Substring(5));
				else if (m == "judge-hello") { helloSeen = true; if (Judge.Done) PostJudgeReady(); }
				else if (m.StartsWith("judge:")) RunJudge(m.Substring(6));
			};
			// 컴파일러 찾기는 시간이 걸릴 수 있으므로 뒤에서 한다
			System.Threading.Tasks.Task.Run(() => { Judge.Detect(); BeginInvoke((Action)(() => { if (helloSeen) PostJudgeReady(); })); });
			cw.Navigate("https://app.local/index.html");
		}

		bool helloSeen;
		void PostJudgeReady()
		{
			string name = Judge.Compiler == null ? "" : Path.GetFileNameWithoutExtension(Judge.Compiler);
			try { web.CoreWebView2.PostWebMessageAsJson("{\"type\":\"judge-ready\",\"ok\":" + (Judge.Compiler != null ? "true" : "false") + ",\"name\":" + Judge.Json(name) + "}"); } catch { }
		}
		// 형식: judge:번호\n소스
		async void RunJudge(string msg)
		{
			int nl = msg.IndexOf('\n');
			if (nl < 0) return;
			string id = msg.Substring(0, nl);
			var r = await Judge.Run(msg.Substring(nl + 1));
			try { web.CoreWebView2.PostWebMessageAsJson("{\"type\":\"judge\",\"id\":" + Judge.Json(id) + ",\"stage\":" + Judge.Json(r.Stage) + ",\"out\":" + Judge.Json(r.Out) + "}"); } catch { }
		}

		// 임시 파일에 쓴 뒤 바꿔 넣어서, 쓰는 도중 꺼져도 이전 백업이 남는다. 날짜별 사본은 14개까지 둔다
		void WriteBackup(string json)
		{
			try
			{
				if (string.IsNullOrEmpty(json) || json[0] != '{') return;
				Directory.CreateDirectory(BackupDir);
				string tmp = BackupFile + ".tmp";
				File.WriteAllText(tmp, json, new System.Text.UTF8Encoding(false));
				if (File.Exists(BackupFile)) File.Replace(tmp, BackupFile, null);
				else File.Move(tmp, BackupFile);
				string daily = Path.Combine(BackupDir, "state-" + DateTime.Now.ToString("yyyy-MM-dd") + ".json");
				File.Copy(BackupFile, daily, true);
				var old = new DirectoryInfo(BackupDir).GetFiles("state-*.json");
				Array.Sort(old, (a, b) => string.CompareOrdinal(b.Name, a.Name));
				for (int i = 14; i < old.Length; i++) old[i].Delete();
			}
			catch { }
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
