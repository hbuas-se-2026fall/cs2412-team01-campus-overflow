# CampusOverflow 八条验收（本地 nginx 反代版，不需要 Docker）
# 用法：
#   powershell -ExecutionPolicy Bypass -File check-8.ps1
#   powershell -ExecutionPolicy Bypass -File check-8.ps1 -Base http://127.0.0.1:8080
param(
  [string]$Base = 'http://127.0.0.1:8080',
  [string]$Username = '20269001',
  [string]$Password = 'Campus2026'
)

$ErrorActionPreference = 'Continue'
Add-Type -AssemblyName System.Web
$session = New-Object Microsoft.PowerShell.Commands.WebRequestSession
$rows = @()

function Decode($content) {
  if ($null -eq $content) { return '' }
  if ($content -is [byte[]]) { return [Text.Encoding]::UTF8.GetString($content) }
  return [string]$content
}
function Get-Http($url) {
  try {
    $r = Invoke-WebRequest -Uri $url -WebSession $script:session -UseBasicParsing -TimeoutSec 20 -ErrorAction Stop
    return [pscustomobject]@{ code = [int]$r.StatusCode; text = (Decode $r.Content) }
  } catch {
    $resp = $_.Exception.Response
    return [pscustomobject]@{ code = $(if ($resp) { [int]$resp.StatusCode } else { 0 }); text = '' }
  }
}
function Post-Http($url, $json) {
  $headers = @{}
  $token = Get-Xsrf
  if ($token) { $headers['X-XSRF-TOKEN'] = $token }
  $params = @{
    Uri = $url; Method = 'Post'; WebSession = $script:session; UseBasicParsing = $true
    TimeoutSec = 20; Headers = $headers
  }
  if ($json) {
    $params.Body = [Text.Encoding]::UTF8.GetBytes($json)
    $params.ContentType = 'application/json; charset=utf-8'
  }
  try {
    $r = Invoke-WebRequest @params -ErrorAction Stop
    return [pscustomobject]@{ code = [int]$r.StatusCode; text = (Decode $r.Content) }
  } catch {
    $resp = $_.Exception.Response
    return [pscustomobject]@{ code = $(if ($resp) { [int]$resp.StatusCode } else { 0 }); text = '' }
  }
}
function Get-Xsrf {
  $c = $script:session.Cookies.GetCookies([uri]$script:Base) | Where-Object { $_.Name -eq 'XSRF-TOKEN' }
  if (-not $c) { return $null }
  return [System.Web.HttpUtility]::UrlDecode($c.Value)
}
function Record($name, $ok, $detail) {
  $script:rows += [pscustomobject]@{ 断言 = $name; 结果 = $(if ($ok) { 'PASS' } else { 'FAIL' }); 详情 = $detail }
  $color = if ($ok) { 'Green' } else { 'Red' }
  Write-Host ("[{0}] {1} — {2}" -f $(if ($ok) { 'PASS' } else { 'FAIL' }), $name, $detail) -ForegroundColor $color
}

Write-Host "目标：$Base" -ForegroundColor Cyan

# 1 首页
$r = Get-Http "$Base/"
Record '1 首页 GET /' ($r.code -eq 200) "HTTP $($r.code)"

# 2 SPA 回退
$r = Get-Http "$Base/questions"
Record '2 SPA 回退 GET /questions' ($r.code -eq 200) "HTTP $($r.code)"

# 3 健康检查
$r = Get-Http "$Base/actuator/health"
Record '3 健康检查 /actuator/health' ($r.code -eq 200 -and $r.text -match '"status"\s*:\s*"UP"') "HTTP $($r.code) $($r.text)"

# 4 CSRF
$r = Get-Http "$Base/api/v1/auth/csrf"
$token = Get-Xsrf
Record '4 取 CSRF /auth/csrf' ($r.code -eq 200 -and [bool]$token) "HTTP $($r.code) token=$([bool]$token)"

# 5 注册
$reg = '{"username":"' + $Username + '","password":"' + $Password + '","displayName":"Acc' + $Username + '","email":"acc' + $Username + '@campus.edu"}'
$r = Post-Http "$Base/api/v1/auth/register" $reg
Record '5 注册 POST /auth/register' ($r.code -in 201, 200, 409) "HTTP $($r.code)$(if ($r.code -eq 409) { '（账号已存在，继续登录）' } else { '' })"

# 6 登录
$null = Get-Http "$Base/api/v1/auth/csrf"
$login = '{"username":"' + $Username + '","password":"' + $Password + '"}'
$r = Post-Http "$Base/api/v1/auth/login" $login
Record '6 登录 POST /auth/login' ($r.code -in 200, 204) "HTTP $($r.code)"

# 7 会话
$r = Get-Http "$Base/api/v1/auth/me"
Record '7 会话 GET /auth/me' ($r.code -eq 200) "HTTP $($r.code) $($r.text)"

# 8 登出后失效
$r1 = Post-Http "$Base/api/v1/auth/logout" $null
$r2 = Get-Http "$Base/api/v1/auth/me"
Record '8 登出后 /auth/me 应 401' ($r2.code -eq 401) "logout=$($r1.code) me=$($r2.code)"

Write-Host ''
Write-Host '===== 验收汇总 =====' -ForegroundColor Cyan
$rows | Format-Table -AutoSize | Out-String | Write-Host
$pass = ($rows | Where-Object { $_.结果 -eq 'PASS' }).Count
$color = if ($pass -eq $rows.Count) { 'Green' } else { 'Yellow' }
Write-Host ("通过 {0}/{1}" -f $pass, $rows.Count) -ForegroundColor $color
