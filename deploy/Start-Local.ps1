param([switch]$AllServices)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root
$runtime = Join-Path $root '.local'
$java = Join-Path ((Get-ChildItem "$runtime/tools" -Directory -Filter 'zulu*' | Select-Object -First 1).FullName) 'bin/java.exe'
$records = @()
if (Test-Path "$runtime/run/processes.json") { $records = (Get-Content "$runtime/run/processes.json" -Raw | ConvertFrom-Json) }
function Test-LocalPort($port) {
    $client=New-Object System.Net.Sockets.TcpClient
    try { return ($client.ConnectAsync('127.0.0.1',$port).Wait(300) -and $client.Connected) }
    catch { return $false }
    finally { $client.Dispose() }
}
function Launch($name, $port, $exe, $arguments, $cwd=$root) {
    if (Test-LocalPort $port) { Write-Host "$name already listening on $port"; return }
    $proc = Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory $cwd -WindowStyle Hidden -RedirectStandardOutput "$runtime/logs/$name.out.log" -RedirectStandardError "$runtime/logs/$name.err.log" -PassThru
    if($name -eq 'rabbitmq'){$script:launchedRabbit=$true}
    if($name -eq 'mysql'){$script:launchedMysql=$true}
    $script:records = @($script:records | Where-Object { $_.Name -ne $name }) + @([pscustomobject]@{Name=$name; Id=$proc.Id; StartTicks=$proc.StartTime.ToUniversalTime().Ticks})
    $script:records | ConvertTo-Json | Set-Content "$runtime/run/processes.json" -Encoding UTF8
    Write-Host "$name started (PID $($proc.Id))"
}
$launchedMysql=$false
Launch 'mysql' 8081 'C:/Program Files/MySQL/MySQL Server 8.0/bin/mysqld.exe' "--defaults-file=$runtime/config/mysql.ini"
if($launchedMysql){
    for($i=0;$i -lt 30;$i++){
        if(Test-LocalPort 8081){break}
        Start-Sleep -Seconds 1
    }
    $listener=Get-NetTCPConnection -LocalPort 8081 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
    if(-not $listener){throw 'Project MySQL startup timed out'}
    $server=Get-CimInstance Win32_Process -Filter "ProcessId=$($listener.OwningProcess)"
    if($server.CommandLine -notlike "*--defaults-file=$runtime/config/mysql.ini*"){throw 'Unexpected process on project MySQL port'}
    $proc=Get-Process -Id $listener.OwningProcess
    $records=@($records | Where-Object {$_.Name -ne 'mysql-server'}) + @([pscustomobject]@{Name='mysql-server';Id=$proc.Id;StartTicks=$proc.StartTime.ToUniversalTime().Ticks})
    $records | ConvertTo-Json | Set-Content "$runtime/run/processes.json" -Encoding UTF8
}
Launch 'redis' 6379 'C:/work_software/Redis/redis-server.exe' "--bind 127.0.0.1 --port 6379 --dir $runtime/data --logfile $runtime/logs/redis.log"
Launch 'mongodb' 27017 "$runtime/tools/mongodb/bin/mongod.exe" "--dbpath $runtime/data/mongodb --bind_ip 127.0.0.1 --port 27017 --logpath $runtime/logs/mongodb.log --logappend"
$env:ERLANG_HOME = 'C:/work_software/RabbitMQ/Erlang OTP'
$env:RABBITMQ_BASE = "$runtime/data/rabbitmq"
$env:RABBITMQ_NODE_IP_ADDRESS = '127.0.0.1'
$launchedRabbit=$false
Launch 'rabbitmq' 5672 'cmd.exe' '/c "C:\work_software\RabbitMQ\rabbitmq_server-4.0.7\sbin\rabbitmq-server.bat"'
$broker=$null
for($i=0;$i -lt 30;$i++){
    $broker=Get-NetTCPConnection -LocalPort 5672 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
    if($broker){break}
    Start-Sleep -Seconds 1
}
if(-not $broker){throw 'RabbitMQ startup timed out; check .local/logs/rabbitmq.err.log'}
if($launchedRabbit){
    $brokerProcess=Get-Process -Id $broker.OwningProcess
    $records=@($records | Where-Object {$_.Name -ne 'rabbitmq-broker'}) + @([pscustomobject]@{Name='rabbitmq-broker';Id=$brokerProcess.Id;StartTicks=$brokerProcess.StartTime.ToUniversalTime().Ticks})
    $records | ConvertTo-Json | Set-Content "$runtime/run/processes.json" -Encoding UTF8
}
$nacos = "$runtime/tools/nacos"
Launch 'nacos' 8848 $java "-Xms64m -Xmx256m -XX:ActiveProcessorCount=2 -Dnacos.standalone=true -Dnacos.home=$nacos -jar $nacos/target/nacos-server.jar --spring.config.location=$nacos/conf/application.properties --logging.config=$nacos/conf/nacos-logback.xml --server.address=127.0.0.1" $nacos
$ready=$false
for($i=0;$i -lt 60;$i++) {
    try { $response=Invoke-WebRequest 'http://127.0.0.1:8848/nacos/v1/console/health/readiness' -UseBasicParsing -TimeoutSec 2; if($response.StatusCode -eq 200){$ready=$true;break} } catch {}
    Start-Sleep -Seconds 1
}
if(-not $ready){throw 'Nacos startup timed out; check .local/logs/nacos.err.log'}
$services = @(@('service-cmn',8202),@('service-hosp',8201),@('service-user',8160),@('service-order',8206),@('service-statistics',8208),@('service-msm',8204))
if($AllServices){$services += @(@('service-oss',8205),@('service-task',8207))}
foreach($service in $services){
    $name=$service[0];$jar="$root/yygh-parent/service/$name/target/$name-1.0.jar"
    if($name -eq 'service-cmn'){$jar="$root/yygh-parent/service/$name/target/$name.jar"}
    if(-not(Test-Path $jar)){throw "Missing $jar; build the project first"}
    Launch $name $service[1] $java "-Xms32m -Xmx160m -XX:ActiveProcessorCount=2 -jar $jar --spring.profiles.active=dev,local-demo --demo.enabled=true --server.address=127.0.0.1 --spring.cloud.nacos.discovery.ip=127.0.0.1 --spring.datasource.hikari.minimum-idle=1 --spring.datasource.hikari.maximum-pool-size=5"
}
Launch 'gateway' 80 $java "-Xms32m -Xmx160m -XX:ActiveProcessorCount=2 -jar $root/yygh-parent/service-gateway/target/service-gateway-1.0.jar --spring.config.location=file:$root/yygh-parent/service-gateway/src/main/resources/application.properties --spring.profiles.active=dev,local-demo --demo.enabled=true --server.address=127.0.0.1 --spring.cloud.nacos.discovery.ip=127.0.0.1"
Launch 'hospital-manage' 9998 $java "-Xms32m -Xmx128m -XX:ActiveProcessorCount=2 -jar $root/yygh-parent/hospital-manage/target/hospital-manage-0.0.1-SNAPSHOT.jar --server.address=127.0.0.1 --spring.datasource.hikari.minimum-idle=1 --spring.datasource.hikari.maximum-pool-size=5"
$env:NODE_OPTIONS='--openssl-legacy-provider'
$env:NUXT_ENV_LOCAL_DEMO='true'
Launch 'admin' 9528 'python.exe' "-m http.server 9528 --bind 127.0.0.1 --directory $root/yygh-vue-demo/vue-admin-template-test/dist"
Launch 'site' 3000 'node.exe' 'node_modules/nuxt/bin/nuxt.js --hostname 127.0.0.1 --port 3000' "$root/yygh-vue-demo/yygh-site"
Write-Host 'Admin: http://localhost:9528 | Site: http://localhost:3000 | Hospital simulator: http://localhost:9998'
Write-Host 'Backend services may need another 30-60 seconds. Logs: .local/logs'
$demoReady=$false
for($i=0;$i -lt 60;$i++){
    try {
        $response=Invoke-RestMethod 'http://127.0.0.1/admin/hosp/hospitalSet/findAll' -TimeoutSec 2
        if($response.code -eq 200){$demoReady=$true;break}
    } catch {}
    Start-Sleep -Seconds 1
}
if(-not $demoReady){throw 'Demo initialization timed out; check gateway and service-hosp logs'}
& python.exe "$root/deploy/prepare_demo.py"
if($LASTEXITCODE -ne 0){throw 'Demo data preparation failed; check .local/logs and run deploy/prepare_demo.py again'}
Write-Host 'Local demo hospital and future schedules are ready.'
