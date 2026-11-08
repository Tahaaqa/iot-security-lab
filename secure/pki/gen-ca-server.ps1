# Generates the lab CA and the broker server certificate (EC P-256).
# OpenSSL runs in a container (alpine/openssl). LAB USE ONLY.
$ErrorActionPreference = "Stop"
$secure = Split-Path -Parent $PSScriptRoot
$certs  = Join-Path $secure "certs"
$pki    = Join-Path $secure "pki"
New-Item -ItemType Directory -Force $certs | Out-Null

function Run-Openssl {
    docker run --rm -v "${certs}:/certs" -v "${pki}:/pki:ro" -w /certs alpine/openssl @args
    if ($LASTEXITCODE -ne 0) { throw "openssl failed: $args" }
}

# 1) Certificate authority
Run-Openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out ca.key
Run-Openssl req -x509 -new -key ca.key -sha256 -days 1825 `
    -subj "/C=TN/O=IoT Security Lab/CN=IoT Lab Root CA" `
    -addext "basicConstraints=critical,CA:TRUE" `
    -addext "keyUsage=critical,keyCertSign,cRLSign" `
    -out ca.crt

# 2) Server key, CSR, certificate signed by the CA
Run-Openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out server.key
Run-Openssl req -new -key server.key `
    -subj "/C=TN/O=IoT Security Lab/CN=mosquitto-lab" -out server.csr
Run-Openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial `
    -out server.crt -days 365 -sha256 -extfile /pki/server-ext.cnf -extensions v3_server
# 3) Verification
Run-Openssl verify -CAfile ca.crt server.crt
Run-Openssl x509 -in server.crt -noout -subject -issuer -dates -ext "subjectAltName,extendedKeyUsage"