Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "c:\Users\saffi\OneDrive\Desktop\marine debris"
WshShell.Run "launch_dashboard.bat", 1, False
