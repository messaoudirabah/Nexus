@echo off
set SCRIPT="%TEMP%\%RANDOM%-%RANDOM%-%RANDOM%-%RANDOM%.vbs"
set ShortcutPath="%USERPROFILE%\Desktop\Nexus Finance Pro.lnk"
set TargetPath="%~dp0launcher.py"
set IconPath="%~dp0nexus.png"
set WorkingDir="%~dp0"

echo Set oWS = WScript.CreateObject("WScript.Shell") >> %SCRIPT%
echo sLinkFile = %ShortcutPath% >> %SCRIPT%
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> %SCRIPT%
echo oLink.TargetPath = "pythonw.exe" >> %SCRIPT%
echo oLink.Arguments = Chr(34) ^& %TargetPath% ^& Chr(34) >> %SCRIPT%
echo oLink.IconLocation = %IconPath% >> %SCRIPT%
echo oLink.WorkingDirectory = %WorkingDir% >> %SCRIPT%
echo oLink.Save >> %SCRIPT%

cscript /nologo %SCRIPT%
del %SCRIPT%

echo ========================================
echo   Nexus Shortcut Created on Desktop! 🚀
echo ========================================
pause
