# Copies the broker config and TLS material into a Docker volume with strict
# ownership (uid/gid 1883 = mosquitto) and permissions. LAB USE ONLY.
# Run again after any change to the config, the ACL or the certificates.
$ErrorActionPreference = "Stop"
$secure = $PSScriptRoot
$conf   = Join-Path $secure "mosquitto\config"
$certs  = Join-Path $secure "certs"

docker volume create mosq-secure-files | Out-Null
docker run --rm `
  -v mosq-secure-files:/dst `
  -v "${conf}\mosquitto.conf:/src/mosquitto.conf:ro" `
  -v "${conf}\acl.conf:/src/acl.conf:ro" `
  -v "${certs}\ca.crt:/src/ca.crt:ro" `
  -v "${certs}\server.crt:/src/server.crt:ro" `
  -v "${certs}\server.key:/src/server.key:ro" `
  alpine:3.20 sh -c "set -e; cp /src/* /dst/; chown -R 1883:1883 /dst; chmod 0700 /dst; chmod 0600 /dst/*; ls -ln /dst"
if ($LASTEXITCODE -ne 0) { throw "provisioning failed" }