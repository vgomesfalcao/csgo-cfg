param($cfg)
$game="C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game"
$a = "-customLoader -noGui -autoStart -hookDllPath `"C:\Tools\HLAE\x64\AfxHookSource2.dll`" -programPath `"$game\bin\win64\cs2.exe`" -cmdLine `"-steam -insecure -novid -console -condebug -fullscreen -w 1280 -h 1024 +exec velho +exec $cfg`""
$act = New-ScheduledTaskAction -Execute "C:\Tools\HLAE\HLAE.exe" -Argument $a -WorkingDirectory "C:\Tools\HLAE"
$pr = New-ScheduledTaskPrincipal -UserId "vinicius" -LogonType Interactive
Register-ScheduledTask -TaskName "csrec" -Action $act -Principal $pr -Force | Out-Null
Start-ScheduledTask -TaskName "csrec"
