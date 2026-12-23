$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
Set-Location $root
$env:JAVA_HOME=(Get-ChildItem "$root/.local/tools" -Directory -Filter 'zulu*' | Select-Object -First 1).FullName
$env:Path="$env:JAVA_HOME\bin;$env:Path"
$cache="-Dmaven.repo.local=$root/.local/m2"
$maven=(Get-Command mvn.cmd -ErrorAction SilentlyContinue).Source
if(-not $maven){$maven='C:/workplace/program/maven/apache-maven-3.9.14/bin/mvn.cmd'}
& $maven -o -gs .local/maven-settings.xml -s .local/maven-settings.xml -f .local/pom.xml -B -ntp '-Dtest=JwtRegressionTest,BookingRegressionTest' '-Dsurefire.failIfNoSpecifiedTests=false' $cache install
if($LASTEXITCODE -ne 0){throw 'Backend build failed'}
$env:NODE_OPTIONS='--openssl-legacy-provider'
& npm.cmd run build --prefix yygh-vue-demo/vue-admin-template-test
if($LASTEXITCODE -ne 0){throw 'Admin build failed'}
