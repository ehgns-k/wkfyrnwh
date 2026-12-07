using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Text;
using System.Threading;
using System.Threading.Tasks;

namespace StudyShell
{
	// 코드 채점: 이 컴퓨터의 clang 또는 gcc로 테스트 프로그램을 컴파일해 실행한다.
	static class Judge
	{
		public static string Compiler;   // 찾은 컴파일러 경로. 없으면 null
		public static bool Done;         // 찾기를 마쳤는지
		static readonly SemaphoreSlim gate = new SemaphoreSlim(2);
		static readonly string Root = Path.Combine(Path.GetTempPath(), AppConfig.DataFolder + "-judge");

		static IEnumerable<string> Candidates()
		{
			var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
			var path = (Environment.GetEnvironmentVariable("PATH") ?? "").Split(';');
			string pf = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles);
			var list = new List<string>();
			foreach (var name in new[] { "clang.exe", "gcc.exe" })
				foreach (var d in path)
					if (d.Trim().Length > 0) list.Add(Path.Combine(d.Trim().Trim('"'), name));
			list.Add(Path.Combine(pf, @"LLVM\bin\clang.exe"));
			foreach (var r in new[] { @"C:\msys64", @"C:\msys2" })
				foreach (var sub in new[] { @"ucrt64\bin\gcc.exe", @"mingw64\bin\gcc.exe", @"clang64\bin\clang.exe", @"ucrt64\bin\clang.exe", @"mingw64\bin\clang.exe" })
					list.Add(Path.Combine(r, sub));
			list.Add(@"C:\MinGW\bin\gcc.exe");
			foreach (var c in list)
			{
				string full;
				try { full = Path.GetFullPath(c); } catch { continue; }
				if (seen.Add(full) && File.Exists(full)) yield return full;
			}
		}

		// 실제로 컴파일, 실행이 되는 첫 컴파일러를 고른다 (clang만 있고 링커가 없으면 다음 후보로)
		public static void Detect()
		{
			const string hello = "#include <stdio.h>\nint main(void) { printf(\"ok 한글\\n\"); return 0; }\n";
			foreach (var c in Candidates())
			{
				var r = RunSource(c, hello, 30000);
				if (r.Stage == "ok" && r.Out.Trim() == "ok 한글") { Compiler = c; break; }
			}
			Done = true;
		}

		public class Result { public string Stage; public string Out; }

		public static async Task<Result> Run(string src)
		{
			if (Compiler == null) return new Result { Stage = "host", Out = "" };
			await gate.WaitAsync();
			try { return await Task.Run(() => RunSource(Compiler, src, 20000)); }
			finally { gate.Release(); }
		}

		static Result RunSource(string cc, string src, int compileMs)
		{
			string dir = Path.Combine(Root, Guid.NewGuid().ToString("N"));
			try
			{
				Directory.CreateDirectory(dir);
				string c = Path.Combine(dir, "t.c"), exe = Path.Combine(dir, "t.exe");
				File.WriteAllText(c, src, new UTF8Encoding(false));
				var comp = Exec(cc, "-std=c11 -w -O0 -o \"" + exe + "\" \"" + c + "\"", dir, compileMs, true);
				if (comp == null) return new Result { Stage = "compile", Out = "timeout" };
				if (comp.Item1 != 0 || !File.Exists(exe)) return new Result { Stage = "compile", Out = comp.Item2 };
				var run = Exec(exe, "", dir, 3000, false);
				if (run == null) return new Result { Stage = "timeout", Out = "" };
				if (run.Item1 != 0) return new Result { Stage = "crash", Out = run.Item2 };
				return new Result { Stage = "ok", Out = run.Item2 };
			}
			catch (Exception ex) { return new Result { Stage = "host", Out = ex.Message }; }
			finally { try { Directory.Delete(dir, true); } catch { } }
		}

		// (종료 코드, 출력) 또는 시간 초과면 null
		static Tuple<int, string> Exec(string file, string args, string dir, int ms, bool withErr)
		{
			var psi = new ProcessStartInfo(file, args)
			{
				WorkingDirectory = dir, UseShellExecute = false, CreateNoWindow = true,
				RedirectStandardOutput = true, RedirectStandardError = true,
				StandardOutputEncoding = Encoding.UTF8, StandardErrorEncoding = Encoding.UTF8
			};
			// 컴파일러가 찾을 수 있게 컴파일러 폴더를 PATH 앞에 둔다 (msys2의 dll)
			string ccDir = Path.GetDirectoryName(Compiler ?? file);
			psi.EnvironmentVariables["PATH"] = ccDir + ";" + Environment.GetEnvironmentVariable("PATH");
			using (var p = Process.Start(psi))
			{
				var so = p.StandardOutput.ReadToEndAsync();
				var se = p.StandardError.ReadToEndAsync();
				if (!p.WaitForExit(ms)) { try { p.Kill(); } catch { } return null; }
				p.WaitForExit();
				string o = so.Result;
				if (withErr) o += se.Result;
				if (o.Length > 20000) o = o.Substring(0, 20000);
				return Tuple.Create(p.ExitCode, o.Replace("\r\n", "\n"));
			}
		}

		public static string Json(string s)
		{
			var b = new StringBuilder("\"");
			foreach (char ch in s ?? "")
			{
				switch (ch)
				{
					case '"': b.Append("\\\""); break;
					case '\\': b.Append("\\\\"); break;
					case '\n': b.Append("\\n"); break;
					case '\r': b.Append("\\r"); break;
					case '\t': b.Append("\\t"); break;
					default:
						if (ch < 0x20) b.Append("\\u").Append(((int)ch).ToString("x4"));
						else b.Append(ch);
						break;
				}
			}
			return b.Append('"').ToString();
		}
	}
}
