param(
    [string]$BaseUrl = 'http://127.0.0.1:8000',
    [string]$Username
)

$ErrorActionPreference = 'Stop'
$BaseUrl = $BaseUrl.TrimEnd('/')

if ([string]::IsNullOrWhiteSpace($Username)) {
    $Username = $env:EVAL4_API_USERNAME
}
if ([string]::IsNullOrWhiteSpace($Username)) {
    $Username = Read-Host 'Usuario superusuario'
}

$Password = $env:EVAL4_API_PASSWORD
$PasswordHandle = [IntPtr]::Zero
if ([string]::IsNullOrWhiteSpace($Password)) {
    $SecurePassword = Read-Host 'Contraseña del superusuario' -AsSecureString
    $PasswordHandle = [Runtime.InteropServices.Marshal]::SecureStringToBSTR(
        $SecurePassword
    )
    $Password = [Runtime.InteropServices.Marshal]::PtrToStringBSTR(
        $PasswordHandle
    )
}

function Invoke-CurlCase {
    param(
        [string]$Name,
        [string]$Method,
        [string]$Path,
        [int]$ExpectedStatus,
        [string]$Token = '',
        [hashtable]$Body = $null
    )

    $responseFile = Join-Path $env:TEMP (
        'eval4-api-' + [Guid]::NewGuid().ToString('N') + '.json'
    )
    $curlArgs = @(
        '--silent',
        '--show-error',
        '--output',
        $responseFile,
        '--write-out',
        '%{http_code}',
        '--request',
        $Method,
        '--header',
        'Accept: application/json'
    )
    if (-not [string]::IsNullOrWhiteSpace($Token)) {
        $curlArgs += @('--header', "Authorization: Bearer $Token")
    }
    $json = $null
    if ($null -ne $Body) {
        $json = ConvertTo-Json -InputObject $Body -Depth 10 -Compress
        $curlArgs += @(
            '--header',
            'Content-Type: application/json',
            '--data-binary',
            '@-'
        )
    }
    $curlArgs += "$BaseUrl$Path"

    try {
        if ($null -ne $json) {
            $statusText = $json | & curl.exe @curlArgs
        }
        else {
            $statusText = & curl.exe @curlArgs
        }
        if ($LASTEXITCODE -ne 0) {
            throw "curl.exe falló en '$Name' con código $LASTEXITCODE."
        }
        $actualStatus = [int]("$statusText".Trim())
        $responseBody = [IO.File]::ReadAllText($responseFile)
    }
    finally {
        if (Test-Path -LiteralPath $responseFile) {
            Remove-Item -LiteralPath $responseFile
        }
    }

    if ($actualStatus -ne $ExpectedStatus) {
        throw (
            "${Name}: esperado HTTP $ExpectedStatus, obtenido HTTP " +
            "$actualStatus. Respuesta: $responseBody"
        )
    }

    Write-Host "$Name | esperado $ExpectedStatus | obtenido $actualStatus | OK"
    return $responseBody
}

$accessToken = ''
$createdProductId = $null
try {
    $listBody = Invoke-CurlCase `
        -Name 'GET listado' `
        -Method 'GET' `
        -Path '/api/productos/' `
        -ExpectedStatus 200
    $products = ConvertFrom-Json -InputObject $listBody
    $products = @($products)
    if ($products.Count -eq 0) {
        throw 'El listado está vacío; se necesita un producto para probar el detalle.'
    }
    if ($products.Count -ne 40) {
        throw "Se esperaban 40 productos de ferretería; se recibieron $($products.Count)."
    }
    Write-Host "El listado contiene $($products.Count) productos."

    $existingProductId = [int]($products[0].id)
    $categoryId = [int]($products[0].categoria)
    $missingProductId = [int](
        ($products | Measure-Object -Property id -Maximum).Maximum + 1000
    )
    $null = Invoke-CurlCase `
        -Name 'GET detalle existente' `
        -Method 'GET' `
        -Path "/api/productos/$existingProductId/" `
        -ExpectedStatus 200
    $null = Invoke-CurlCase `
        -Name 'GET detalle inexistente' `
        -Method 'GET' `
        -Path "/api/productos/$missingProductId/" `
        -ExpectedStatus 404

    $tokenBody = Invoke-CurlCase `
        -Name 'POST obtener token' `
        -Method 'POST' `
        -Path '/api/token/' `
        -ExpectedStatus 200 `
        -Body @{
            username = $Username
            password = $Password
        }
    $tokenPair = $tokenBody | ConvertFrom-Json
    $accessToken = $tokenPair.access

    $refreshBody = Invoke-CurlCase `
        -Name 'POST refrescar token' `
        -Method 'POST' `
        -Path '/api/token/refresh/' `
        -ExpectedStatus 200 `
        -Body @{ refresh = $tokenPair.refresh }
    $rotatedTokens = $refreshBody | ConvertFrom-Json
    if ($rotatedTokens.refresh -eq $tokenPair.refresh) {
        throw 'El endpoint de refresh no rotó el refresh token.'
    }
    $accessToken = $rotatedTokens.access
    $null = Invoke-CurlCase `
        -Name 'POST reutilizar refresh anterior' `
        -Method 'POST' `
        -Path '/api/token/refresh/' `
        -ExpectedStatus 401 `
        -Body @{ refresh = $tokenPair.refresh }

    $tag = [Guid]::NewGuid().ToString('N')
    $productPayload = @{
        nombre = "Prueba API $tag"
        categoria = $categoryId
        precio = '12500.00'
        stock = 4
        imagen_url = 'https://example.com/producto-prueba.jpg'
    }

    $invalidPayload = @{
        nombre = "Prueba inválida $tag"
        categoria = $categoryId
        precio = '0.00'
        stock = -1
        imagen_url = 'https://example.com/producto-prueba.jpg'
    }
    $null = Invoke-CurlCase `
        -Name 'POST creación inválida' `
        -Method 'POST' `
        -Path '/api/productos/' `
        -ExpectedStatus 400 `
        -Token $accessToken `
        -Body $invalidPayload
    $null = Invoke-CurlCase `
        -Name 'POST escritura sin token' `
        -Method 'POST' `
        -Path '/api/productos/' `
        -ExpectedStatus 401 `
        -Body $productPayload

    $createdBody = Invoke-CurlCase `
        -Name 'POST creación válida' `
        -Method 'POST' `
        -Path '/api/productos/' `
        -ExpectedStatus 201 `
        -Token $accessToken `
        -Body $productPayload
    $createdProductId = [int](($createdBody | ConvertFrom-Json).id)

    $productPayload.nombre = "Prueba API actualizada $tag"
    $productPayload.precio = '13000.00'
    $null = Invoke-CurlCase `
        -Name 'PUT actualización completa' `
        -Method 'PUT' `
        -Path "/api/productos/$createdProductId/" `
        -ExpectedStatus 200 `
        -Token $accessToken `
        -Body $productPayload
    $null = Invoke-CurlCase `
        -Name 'PATCH actualización parcial' `
        -Method 'PATCH' `
        -Path "/api/productos/$createdProductId/" `
        -ExpectedStatus 200 `
        -Token $accessToken `
        -Body @{ stock = 6 }
    $null = Invoke-CurlCase `
        -Name 'DELETE eliminación' `
        -Method 'DELETE' `
        -Path "/api/productos/$createdProductId/" `
        -ExpectedStatus 204 `
        -Token $accessToken
    $createdProductId = $null

    Write-Host 'Colección completada correctamente.'
}
finally {
    if ($null -ne $createdProductId -and -not [string]::IsNullOrWhiteSpace($accessToken)) {
        $null = Invoke-CurlCase `
            -Name 'DELETE limpieza del producto de prueba' `
            -Method 'DELETE' `
            -Path "/api/productos/$createdProductId/" `
            -ExpectedStatus 204 `
            -Token $accessToken
    }
    if ($PasswordHandle -ne [IntPtr]::Zero) {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($PasswordHandle)
    }
    $Password = $null
}
