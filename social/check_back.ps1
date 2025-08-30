Param(
  [string]$BaseUrl = "http://127.0.0.1:8000",
  [string]$ApiRoot = "/api/",
  [string]$PostsUrl = "",               # opcional: force ex.: "/api/posts/"
  [string]$UserA = "",
  [string]$PassA = "",
  [string]$UserB = "",
  [string]$PassB = ""
)

# ---------------- helpers ----------------

function Join-Url([string]$base,[string]$path){
  if ($path -match '^https?://') { return $path }
  if ($base.EndsWith('/')) { $base = $base.TrimEnd('/') }
  if (-not $path.StartsWith('/')) { $path = "/$path" }
  return "$base$path"
}
function EnsureSlash([string]$u){ if ($u.EndsWith('/')) { $u } else { "$u/" } }

function Send-Http($Method,$Url,$Headers,$BodyJson){
  try {
    if ($null -ne $BodyJson) {
      $r = Invoke-WebRequest -Method $Method -Uri $Url -Headers $Headers -Body $BodyJson -ContentType 'application/json'
    } else {
      $r = Invoke-WebRequest -Method $Method -Uri $Url -Headers $Headers
    }
    [pscustomobject]@{Method=$Method;Url=$Url;Status=[int]$r.StatusCode;Ok=$true;Content=$r.Content}
  } catch {
    $resp = $_.Exception.Response
    $code = if ($resp) { [int]$resp.StatusCode } else { 0 }
    $text = ""
    if ($resp) {
      try { $sr = New-Object IO.StreamReader($resp.GetResponseStream()); $text = $sr.ReadToEnd(); $sr.Dispose() } catch {}
    }
    [pscustomobject]@{Method=$Method;Url=$Url;Status=$code;Ok=$false;Content=$text}
  }
}

function BasicHeaders($user,$pass){
  $token = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("$user`:$pass"))
  @{ Authorization = "Basic $token"; Accept = 'application/json' }
}

# — no-redirect GET (evita MaximumRedirectionExceeded)
function Get-NoRedirectResponse([string]$url){
  try{
    $req = [System.Net.HttpWebRequest]::Create($url)
    $req.Method = 'GET'
    $req.AllowAutoRedirect = $false
    $req.Accept = 'text/html'
    $resp = $req.GetResponse()
    return $resp
  } catch [System.Net.WebException]{
    return $_.Exception.Response
  } catch {
    return $null
  }
}

$HAnon = @{ Accept = 'application/json' }
$HA    = if ($UserA -and $PassA) { BasicHeaders $UserA $PassA } else { $null }
$HB    = if ($UserB -and $PassB) { BasicHeaders $UserB $PassB } else { $null }

# --------------- API discovery ---------------
$ApiIndex = $null
try {
  $ApiIndex = Invoke-RestMethod -Method GET -Uri (Join-Url $BaseUrl $ApiRoot) -Headers @{Accept='application/json'}
} catch { }

function Find-Endpoint($idx,$nameRegex){
  if (-not $idx) { return $null }
  foreach($p in $idx.psobject.Properties){
    if ($p.Name -match $nameRegex) { return $p.Value }
  }
  return $null
}

if (-not $PostsUrl -or $PostsUrl -eq "") {
  $PostsUrl = Find-Endpoint $ApiIndex "post"
  if (-not $PostsUrl) {
    # fallback conservador
    $PostsUrl = Join-Url $BaseUrl (EnsureSlash ($ApiRoot.TrimEnd('/') + "/posts"))
  }
}
$PostsUrl = EnsureSlash $PostsUrl

# tenta deduzir o campo usado para criar post (content/text/body/…)
function GuessPostField($ListUrl,$Headers){
  try {
    $opt = Invoke-RestMethod -Method OPTIONS -Uri $ListUrl -Headers $Headers
    $cands = @('content','text','body','message','description')
    foreach($k in $cands){ if ($opt.actions.POST.$k) { return $k } }
  } catch { }
  return 'content'
}
$PostField = if ($HA) { GuessPostField $PostsUrl $HA } else { 'content' }

$results = New-Object System.Collections.ArrayList
$script:hadHardError = $false

function Add-Result([string]$name,[bool]$pass,[string]$details){
  [void]$results.Add([pscustomobject]@{ Check=$name; Pass=$pass; Details=$details })
}

Write-Host "BaseUrl: $BaseUrl"
Write-Host "ApiRoot: $ApiRoot"
Write-Host "PostsUrl: $PostsUrl"
Write-Host "PostField: $PostField"
Write-Host ""

# ---------------- G.1 REST + métodos ----------------

# 1) GET lista anônimo -> 200
$r = Send-Http GET $PostsUrl $HAnon $null
Add-Result "GET lista (anon)" ($r.Status -eq 200) "Status=$($r.Status)"

# 2) POST lista anônimo -> 401/403
$body = @{ $PostField = "ps5.1 test anon $(Get-Date -Format s)" } | ConvertTo-Json -Compress
$r = Send-Http POST $PostsUrl $HAnon $body
Add-Result "POST lista (anon bloqueado)" ($r.Status -in 401,403) "Status=$($r.Status)"

# 3) POST lista como A -> 201/200
$postId = $null
if ($HA) {
  $body = @{ $PostField = "ps5.1 test A $(Get-Date -Format s)" } | ConvertTo-Json -Compress
  $r = Send-Http POST $PostsUrl $HA $body
  $ok = $r.Status -in 200,201
  if ($ok) {
    try { $obj = $r.Content | ConvertFrom-Json; $postId = $obj.id } catch { $postId = $null }
  }
  Add-Result "POST lista (A cria)" $ok "Status=$($r.Status); id=$postId"
} else {
  Add-Result "POST lista (A cria)" $false "Credenciais A não fornecidas"
}

# 4) GET detail anon -> 200 (se público)
if ($postId) {
  $detail = (EnsureSlash $PostsUrl) + "$postId/"
  $r = Send-Http GET $detail $HAnon $null
  Add-Result "GET detalhe (anon)" ($r.Status -eq 200) "Status=$($r.Status)"
}

# 5) DELETE detail como B -> 403
if ($postId) {
  if ($HB) {
    $detail = (EnsureSlash $PostsUrl) + "$postId/"
    $r = Send-Http DELETE $detail $HB $null
    Add-Result "DELETE detalhe (B bloqueado)" ($r.Status -eq 403) "Status=$($r.Status)"
  } else {
    Add-Result "DELETE detalhe (B bloqueado)" $false "Credenciais B não fornecidas"
  }
}

# 6) POST detail (método errado) -> 405
if ($postId -and $HA) {
  $detail = (EnsureSlash $PostsUrl) + "$postId/"
  $body = @{ $PostField = "wrong method" } | ConvertTo-Json -Compress
  $r = Send-Http POST $detail $HA $body
  Add-Result "POST no detalhe (405 esperado)" ($r.Status -eq 405) "Status=$($r.Status)"
}

# 7) DELETE detail como dono A -> 204/200
if ($postId -and $HA) {
  $detail = (EnsureSlash $PostsUrl) + "$postId/"
  $r = Send-Http DELETE $detail $HA $null
  Add-Result "DELETE detalhe (A dono)" ($r.Status -in 200,204) "Status=$($r.Status)"
}

# ---------------- checks do site (sem redirecionar) ----------------

# 8) /logout/ via GET -> 405
$resp = Get-NoRedirectResponse (Join-Url $BaseUrl "/logout/")
$code = if ($resp){ [int]$resp.StatusCode } else { 0 }
Add-Result "GET /logout/ (405 esperado)" ($code -eq 405) "Status=$code"

# 9) /settings/profile/ anônimo -> redirect p/ /login/
$resp = Get-NoRedirectResponse (Join-Url $BaseUrl "/settings/profile/")
$code = if ($resp){ [int]$resp.StatusCode } else { 0 }
$loc  = if ($resp){ $resp.Headers['Location'] } else { $null }
$redir = 301,302,303,307,308
$ok = ($code -in $redir) -and ($loc -match "/login")
Add-Result "Protegido redireciona p/ login" $ok "Status=$code; Location=$loc"

# ---------------- resumo ----------------
Write-Host ""
Write-Host "===== RESULTADOS ====="
$results | Format-Table -AutoSize

$passAll = -not ($results | Where-Object { -not $_.Pass })
Write-Host ""
if ($passAll -and -not $script:hadHardError) {
  Write-Host "✅ TODOS OS CHECKS PASSARAM" -ForegroundColor Green
} else {
  Write-Host "⚠️  Há falhas nos checks acima" -ForegroundColor Yellow
}
