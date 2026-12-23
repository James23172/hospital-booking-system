$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$file=Join-Path $root '.local/run/processes.json'
if(-not(Test-Path $file)){Write-Host 'No recorded processes';exit}
$records=(Get-Content $file -Raw | ConvertFrom-Json)
$records=$records | Where-Object { $_.Name -and $_.Id } | Sort-Object { $_.Name -in @('mysql','mysql-server','redis','mongodb','rabbitmq','rabbitmq-broker','nacos') }
foreach($record in $records){
    $proc=Get-Process -Id $record.Id -ErrorAction SilentlyContinue
    if($proc -and $proc.StartTime.ToUniversalTime().Ticks -eq $record.StartTicks){
        Stop-Process -Id $proc.Id
        Wait-Process -Id $proc.Id -Timeout 30 -ErrorAction SilentlyContinue
        Write-Host "Stopped $($record.Name)"
    }
}
Write-Host 'Project processes stopped; database files are retained.'
