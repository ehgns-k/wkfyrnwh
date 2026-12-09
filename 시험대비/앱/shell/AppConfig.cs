using System;
using System.IO;
using System.Text.RegularExpressions;

namespace StudyShell
{
	// 실행 파일 옆의 app.json (subject/build.py가 만든다)
	// { "title": "창 제목", "dataFolder": "%LOCALAPPDATA% 아래 기록 폴더 이름" }
	static class AppConfig
	{
		public static readonly string Title = "시험대비";
		public static readonly string DataFolder = "StudyApp";

		static AppConfig()
		{
			try
			{
				string s = File.ReadAllText(Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "app.json"));
				Title = Read(s, "title") ?? Title;
				DataFolder = Read(s, "dataFolder") ?? DataFolder;
			}
			catch { }
		}

		static string Read(string json, string key)
		{
			var m = Regex.Match(json, "\"" + key + "\"\\s*:\\s*\"((?:[^\"\\\\]|\\\\.)*)\"");
			return m.Success ? Regex.Unescape(m.Groups[1].Value) : null;
		}
	}
}
