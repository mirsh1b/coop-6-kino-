param([Parameter(Mandatory=$true)][string]$Revision)
$ErrorActionPreference='Stop'
$root=(Get-Location).Path
$archive=Join-Path $root 'build/Patrol52-candidate.zip'
$edge=@("$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe", "$([Environment]::GetEnvironmentVariable('ProgramFiles(x86)'))\Microsoft\Edge\Application\msedge.exe") | Where-Object {Test-Path -LiteralPath $_} | Select-Object -First 1
if(-not $edge){throw 'No installed Edge'}
$failed=0
foreach($mode in @('flat','high')){
 $clean=Join-Path $env:RUNNER_TEMP ('Пара '+$mode+' '+[guid]::NewGuid().ToString('N'));Expand-Archive -LiteralPath $archive -DestinationPath $clean
 $game=Join-Path $clean 'Patrol52'
 $meta=Get-Content -Raw -Encoding utf8 -LiteralPath (Join-Path $game 'build.json') | ConvertFrom-Json
 if($meta.build -ne $Revision){throw 'Wrong build'}
 foreach($member in $meta.files.PSObject.Properties){
  if((Get-FileHash -LiteralPath (Join-Path $game $member.Name) -Algorithm SHA256).Hash -ne $member.Value){throw 'Unexpected extracted bytes'}
 }
 # Only alter the explicitly diagnostic extraction; the archive and actual High run are untouched.
 if($mode -eq 'flat'){Copy-Item -LiteralPath (Join-Path $root 'tests/integration/native_flat.mjs') -Destination (Join-Path $game 'assets/visual/stage.mjs') -Force}
 $port=if($mode -eq 'flat'){43852}else{43853}
 $h=Start-Process -FilePath $env:ComSpec -ArgumentList @('/d','/c',"START.bat --bind 127.0.0.1 --port $port --no-browser") -WorkingDirectory $game -PassThru -WindowStyle Hidden
 try{
  $url="http://127.0.0.1:$port";$live=$false
  foreach($n in 1..30){
   try{$l=Invoke-RestMethod "$url/api/lobby" -TimeoutSec 2;if($l.protocol -eq 1){$live=$true;break}}catch{}
   Start-Sleep -Milliseconds 500
  }
  if(-not $live){Write-Output ("mode={0} startupFailed=true" -f $mode);$failed++;continue}
  $file=Join-Path $clean 'redacted-pair.json'
  python tests/integration/native_pair.py --origin $url --browser $edge --build $Revision --mode $mode --save-dir (Join-Path $game 'saves') --output $file --timeout 120
  $rc=$LASTEXITCODE
  if(Test-Path -LiteralPath $file){
   $r=Get-Content -LiteralPath $file -Encoding utf8 -Raw | ConvertFrom-Json
   Write-Output ("mode={0} check={1} passed={2} outcome={3} panels={4} profile={5} errors={6} replicas={7}" -f $mode,$r.check,$r.passed,$r.outcomeCode,$r.bothChoicePanels,$r.profileVerified,$r.errors,($r.hostFinal|ConvertTo-Json -Compress -Depth 7))
   foreach($seat in 'denis','vera'){
    $x=$r.lastView.$seat;Write-Output ("mode={0} seat={1} graphics={2}/{3} draws={4} display={5} outgoing={6}" -f $mode,$seat,$x.backend,$x.quality,$x.draws,($x.local.display|ConvertTo-Json -Compress),(@($x.local.recent|Select-Object -Last 3)|ConvertTo-Json -Depth 3 -Compress))
   }
  }
  if($rc -ne 0){$failed++}
 }finally{if(-not $h.HasExited){taskkill /PID $h.Id /T /F | Out-Null}}
}
if($failed){throw "One or more paired probes failed ($failed); inspect both modes. Not an acceptance."}
Write-Output 'Both diagnostic and actual High branches reached via real controls, paired frames and two validated saved outcomes. No artistic or physical Radmin acceptance.'
