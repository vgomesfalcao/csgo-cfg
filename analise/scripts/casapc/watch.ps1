# Registra GPU/VRAM/FPS enquanto o CS2 estiver aberto. Logs em C:\Tools\csrec\logs
Get-ChildItem C:\Tools\csrec\logs -File -ErrorAction SilentlyContinue | ? { $_.LastWriteTime -lt (Get-Date).AddDays(-30) -or $_.Length -eq 0 } | Remove-Item -Force -ErrorAction SilentlyContinue
# Rodar como administrador antes de jogar; fechar a janela para parar.
$L="C:\Tools\csrec\logs"; New-Item -ItemType Directory -Force $L | Out-Null
$smi="C:\Windows\System32\nvidia-smi.exe"; $pm="C:\Tools\PresentMon\PresentMon.exe"
Write-Host "Monitor ativo. Pode abrir o CS2 e jogar. Feche esta janela quando terminar."
while($true){
  $cs=Get-Process cs2 -ErrorAction SilentlyContinue | Select -First 1
  if(-not $cs){ Start-Sleep 5; continue }
  $ts=Get-Date -Format "yyyyMMdd_HHmmss"
  Write-Host "CS2 detectado, gravando ($ts)..."
  $g=Start-Process $smi -ArgumentList "--query-gpu=timestamp,temperature.gpu,fan.speed,clocks.gr,clocks.mem,power.draw,utilization.gpu,memory.used,clocks_event_reasons.active --format=csv -l 1 -f $L\gpu_$ts.csv" -WindowStyle Hidden -PassThru
  Get-Process PresentMon -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue; Start-Sleep 1
  $f=Start-Process $pm -ArgumentList "--process_name cs2.exe --output_file $L\frames_$ts.csv --terminate_on_proc_exit --no_console_stats --stop_existing_session --session_name csrec" -WindowStyle Hidden -PassThru
  $out="$L\vram_$ts.csv"; "time,dedicated_mb,shared_mb,ram_mb" | Out-File $out -Encoding ascii
  while(-not $cs.HasExited){
    try{
      $c=Get-Counter "\GPU Process Memory(pid_$($cs.Id)*)\Dedicated Usage","\GPU Process Memory(pid_$($cs.Id)*)\Shared Usage" -ErrorAction Stop
      $d=[int](($c.CounterSamples | ? Path -like '*dedicated*' | Measure CookedValue -Sum).Sum/1MB)
      $s=[int](($c.CounterSamples | ? Path -like '*shared*' | Measure CookedValue -Sum).Sum/1MB)
      $cs.Refresh(); "$(Get-Date -Format HH:mm:ss),$d,$s,$([int]($cs.WorkingSet64/1MB))" | Add-Content $out
    } catch {}
    Start-Sleep 2
  }
  Stop-Process -Id $g.Id -ErrorAction SilentlyContinue
  Start-Sleep 5; if(-not $f.HasExited){ Stop-Process -Id $f.Id -Force -ErrorAction SilentlyContinue }
  Write-Host "CS2 fechado, log salvo."
  Start-Sleep 5
}
