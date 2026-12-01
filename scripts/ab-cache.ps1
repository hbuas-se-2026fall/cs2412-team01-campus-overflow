# A/B 压测：同一台机器、同一份代码，只切换缓存实现（profile: 默认 vs nocache）
param(
  [string]$Profiles = 'dev,demo',
  [string]$Tag = 'cache'
)
$ErrorActionPreference = 'Continue'
$ws = 'E:\HuaweiMoveData\Users\36851\Documents\deepseek-harness\default-workspace\campus-overflow-audit'
$t = Join-Path $ws 'tools'
$jdk = Join-Path $t 'jdk21\jdk-21.0.13.1+2'
$jar = Join-Path $ws 'repo\backend\co-bootstrap\target\campus-overflow.jar'
$env:PATH = "$t\node\node-v20.18.1-win-x64;$env:PATH"

$envMap = @{}
Get-Content (Join-Path $ws 'repo\deploy\.env') -Encoding UTF8 | Where-Object { $_ -match '^[A-Z_]+=' } | ForEach-Object {
  $k, $v = $_ -split '=', 2; $envMap[$k] = $v
}

Write-Host "== 停止旧后端 =="
Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'java.exe' -and $_.CommandLine -like '*campus-overflow.jar*' } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 2

Write-Host "== 启动后端 profile=$Profiles =="
$env:JAVA_HOME = $jdk
$env:DB_HOST = '127.0.0.1'; $env:DB_PORT = '3306'; $env:DB_NAME = 'campus_overflow'
$env:DB_USER = 'campus'; $env:DB_PASSWORD = $envMap['DB_PASSWORD']
$env:REDIS_HOST = '127.0.0.1'; $env:REDIS_PORT = '6379'
$env:CO_FIELD_KEY = $envMap['CO_FIELD_KEY']; $env:COOKIE_SECURE = 'false'
$env:SPRING_PROFILES_ACTIVE = $Profiles
$log = Join-Path $t "backend-$Tag.log"
Start-Process -FilePath (Join-Path $jdk 'bin\java.exe') -ArgumentList @('-jar', $jar, '--server.port=8081') `
  -RedirectStandardOutput $log -RedirectStandardError (Join-Path $t "backend-$Tag.err.log") -WindowStyle Hidden

for ($i = 0; $i -lt 60; $i++) {
  Start-Sleep -Seconds 2
  try { $r = Invoke-WebRequest -Uri 'http://127.0.0.1:8081/actuator/health' -UseBasicParsing -TimeoutSec 3; if ($r.StatusCode -eq 200) { break } } catch { }
}
Write-Host "后端就绪（$Profiles）"

Write-Host "== 压测：10 并发 / 20s =="
& node (Join-Path $ws 'load-test.mjs') --url http://127.0.0.1:8081 --path /api/v1/questions --duration 20 --concurrency 10 --warmup 3 --json
Write-Host "== 压测：30 并发 / 20s =="
& node (Join-Path $ws 'load-test.mjs') --url http://127.0.0.1:8081 --path /api/v1/questions --duration 20 --concurrency 30 --warmup 3 --json
