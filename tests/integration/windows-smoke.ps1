param([Parameter(Mandatory=$true)][string]$Revision)
$ErrorActionPreference = 'Stop'
$mode = (& python tests/integration/windows_request_mode.py qa/windows.request)
if ($LASTEXITCODE -ne 0) { throw 'Unrecognised Windows test request' }
if ($mode -eq 'paired') {
  & ./tests/integration/windows-pair.ps1 -Revision $Revision
  return
}
$root = (Get-Location).Path
$archive = Join-Path $root 'build/Patrol52-candidate.zip'
$edge = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $edge) { throw 'No installed Edge' }
$env:P52_BROWSER = $edge
$outcomes = @()
foreach ($pass in 0..1) {
  $clean = Join-Path $env:RUNNER_TEMP ('Патруль проверка ' + [guid]::NewGuid().ToString('N'))
  Expand-Archive -LiteralPath $archive -DestinationPath $clean
  $game = Join-Path $clean 'Patrol52'
  $meta = Get-Content -Raw -Encoding utf8 -LiteralPath (Join-Path $game 'build.json') | ConvertFrom-Json
  if ($meta.build -ne $Revision) { throw 'Wrong build' }
  foreach ($member in $meta.files.PSObject.Properties) {
    $actual = (Get-FileHash -LiteralPath (Join-Path $game $member.Name) -Algorithm SHA256).Hash
    if ($actual -ne $member.Value) { throw 'Unexpected extracted content' }
  }
  $port = 43852 + $pass
  $hostprocess = Start-Process -FilePath $env:ComSpec -ArgumentList @('/d','/c',"START.bat --bind 127.0.0.1 --port $port --no-browser") -WorkingDirectory $game -PassThru -WindowStyle Hidden
  try {
    $base = "http://127.0.0.1:$port"
    $live = $false
    foreach($n in 1..30) {
      try { $l = Invoke-RestMethod "$base/api/lobby" -TimeoutSec 2; if ($l.protocol -eq 1) { $live=$true;break } } catch {}
      Start-Sleep -Milliseconds 500
    }
    if (-not $live) { throw 'Embedded runtime/launcher failed to open the lobby' }
    $output = Join-Path $clean 'technical'
    $params = @('tests/integration/duo.py','--origin',$base,'--build',$Revision,'--mode','first','--native-diagnostics','--indices',"$pass","$pass",'--output',$output,'--load-timeout','170','--scene-timeout','170')
    if ($mode -eq 'smoke-warp') {
      # The physical Windows GUI test still has the same production clock, barriers and timeout.
      # WARP is the built-in Microsoft CPU renderer, not player hardware or a game option.
      $params += @('--width','960','--height','540')
      $env:P52_QA_WINDOWS_WARP='1'
      if ($pass -eq 0) {
        & (Join-Path $game 'runtime/python.exe') -B tests/integration/extracted_routes.py $game $Revision
        if ($LASTEXITCODE -ne 0) { throw 'Packaged runtime accelerated route failure' }
      }
    }
    if ($mode -eq 'smoke-viewport') {
      $params += @('--width','960','--height','540')
      Write-Output 'Diagnostic viewport 960x540; same production High mode, same clocks and real inputs. Not shipping-performance evidence.'
    }
    if ($mode -eq 'smoke-contexts') {
      $params += @('--width','960','--height','540','--isolated-contexts')
      Write-Output 'Diagnostic: one Edge process; two independent sessions and role inputs. Same High framebuffer, no virtual clock or forged acknowledgments.'
    }
    if ($pass -eq 1) { $params += '--reconnect' }
    # Keep raw engine errors private to this throwaway VM. Public logs carry technical codes only.
    python @params *> (Join-Path $clean 'private-test-log.txt')
    $rc=$LASTEXITCODE
    $r=$null
    $path=Join-Path $output 'technical.json'
    if (Test-Path -LiteralPath $path) {
      $r=Get-Content -LiteralPath $path -Raw -Encoding utf8 | ConvertFrom-Json
      Write-Output ("pass={0} seatPair={1} phaseA={2} phaseB={3} runtimeErrors={4} outcome={5}" -f $pass,$r.twoIndependentSeats,$r.lastState.denis.phase,$r.lastState.vera.phase,$r.runtimeErrors.Count,$r.outcomeCode)
    }
    if ($r) {
      Write-Output ("smokeStep={0} acceptedVisibleInputs={1}" -f $r.smokeStep,@($r.acceptedInputs | Where-Object { $_ -in @('denis','vera') }).Count)
      if ($mode -eq 'smoke-warp') { Write-Output ("WARP requested; actual WebGL adapter: {0}" -f ($r.adapter | ConvertTo-Json -Compress)) }
      Write-Output ("independentStatic={0}" -f ($r.hostLiveness | ConvertTo-Json -Compress -Depth 4))
      foreach ($seat in @('denis','vera')) {
        $tail=$r.lastState.$seat
        $counts=$r.engine.$seat.geometry
        $n=@($r.phaseChanges.$seat).Count
        Write-Output ("seat={0} phase={1} paused={2} elapsedMs={3} holds={4} transitions={5} submittedFrames={6} drawingBuffer={7} adapterKind={8}" -f $seat,$tail.phase,$tail.paused,$tail.elapsedMs,($tail.pauseReasons -join ','),$n,$counts.stageFrameCount,$counts.stageBuffer,$counts.stageBackend)
        Write-Output ("liveness[{0}]={1}" -f $seat,($r.browserLiveness.$seat | ConvertTo-Json -Compress -Depth 4))
        Write-Output ("scopedPoll[{0}]={1}" -f $seat,($r.pollLiveness.$seat | ConvertTo-Json -Compress -Depth 4))
        Write-Output ("observation[{0}]={1}" -f $seat,($r.callbackLag.$seat | ConvertTo-Json -Compress -Depth 4))
        $claims=@($r.lastSentFrameClaims.$seat);$bounds=@($r.lastBoundaries.$seat);$changes=@($r.phaseChanges.$seat | Select-Object -Last 6)
        Write-Output ("lastActualClaims[{0}]={1}" -f $seat,(@($r.lastNonemptyFrameClaims.$seat) | ConvertTo-Json -Depth 4 -Compress))
        Write-Output ("lastClaims[{0}]={1}" -f $seat,($claims | ConvertTo-Json -Depth 4 -Compress))
        Write-Output ("lastBoundaries[{0}]={1}" -f $seat,($bounds | ConvertTo-Json -Depth 4 -Compress))
        Write-Output ("lastTechnicalChanges[{0}]={1}" -f $seat,($changes | ConvertTo-Json -Depth 4 -Compress))
      }
    }
    if ($rc -ne 0 -or -not $r.outcomeCode) { throw "Windows clean pair $pass failed" }
    $outcomes += $r.outcomeCode
  } finally { if (-not $hostprocess.HasExited) { taskkill /PID $hostprocess.Id /T /F | Out-Null } }
}
if ($outcomes[0] -eq $outcomes[1]) { throw 'Changing both answers did not change the outcome' }
Write-Output 'PASS Windows Server x64, two independent Edge processes, two independently extracted packages, two distinct real outcomes and reconnect. No physical Windows 10/11 or Radmin claim.'
