# Test certificate for negative tests: valid signature from the lab CA, but expired. LAB USE ONLY.
$ErrorActionPreference = "Stop"
$secure = Split-Path -Parent $PSScriptRoot
$certs  = Join-Path $secure "certs"
$pki    = Join-Path $secure "pki"
New-Item -ItemType Directory -Force (Join-Path $certs "negative") | Out-Null

function Run-Openssl {
    docker run --rm -v "${certs}:/certs" -v "${pki}:/pki:ro" -w /certs alpine/openssl @args
    if ($LASTEXITCODE -ne 0) { throw "openssl failed: $args" }
}

Run-Openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out negative/expired.key
Run-Openssl req -new -key negative/expired.key -subj "/C=TN/O=IoT Security Lab/CN=esp32-01" -out negative/expired.csr
Run-Openssl x509 -req -in negative/expired.csr -CA ca.crt -CAkey ca.key -CAcreateserial `
    -out negative/expired.crt -sha256 -extfile /pki/client-ext.cnf -extensions v3_client `
    -not_before 20250101000000Z -not_after 20250102000000Z
Run-Openssl x509 -in negative/expired.crt -noout -subject -dates