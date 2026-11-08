# Issues one client certificate per identity, signed by the lab CA. LAB USE ONLY.
$ErrorActionPreference = "Stop"
$secure = Split-Path -Parent $PSScriptRoot
$certs  = Join-Path $secure "certs"
$pki    = Join-Path $secure "pki"

function Run-Openssl {
    docker run --rm -v "${certs}:/certs" -v "${pki}:/pki:ro" -w /certs alpine/openssl @args
    if ($LASTEXITCODE -ne 0) { throw "openssl failed: $args" }
}

New-Item -ItemType Directory -Force (Join-Path $certs "clients") | Out-Null

foreach ($id in "esp32-01", "dashboard", "admin") {
    Run-Openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out "clients/$id.key"
    Run-Openssl req -new -key "clients/$id.key" -subj "/C=TN/O=IoT Security Lab/CN=$id" -out "clients/$id.csr"
    Run-Openssl x509 -req -in "clients/$id.csr" -CA ca.crt -CAkey ca.key -CAcreateserial `
        -out "clients/$id.crt" -days 365 -sha256 -extfile /pki/client-ext.cnf -extensions v3_client
    Run-Openssl verify -CAfile ca.crt -purpose sslclient "clients/$id.crt"
    Run-Openssl x509 -in "clients/$id.crt" -noout -subject -dates -ext "extendedKeyUsage"
}