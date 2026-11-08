# Network isolation tests (LAB USE ONLY). Run from the project root.
function Run-Probe($net, [string[]]$probeArgs) {
    $r = docker run --rm --network $net -v "${PWD}\audit\probe.py:/app/probe.py:ro" iot-lab-client python /app/probe.py @probeArgs 2>&1
    ($r | Select-Object -Last 1).ToString()
}
function Check($label, $net, $probeArgs, $expectReach) {
    $r = Run-Probe $net $probeArgs
    $reached = $r -match "^(CONNECTED|RESOLVED)"
    $verdict = if ($reached -eq $expectReach) { "OK" } else { "MISMATCH" }
    $exp = if ($expectReach) { "REACHABLE" } else { "BLOCKED" }
    "{0,-50} {1,-40} expected: {2,-10} {3}" -f $label, $r, $exp, $verdict
}

"=== Isolation tests - $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') ==="
docker rm -f probe-apps 2>$null | Out-Null
docker run -d --name probe-apps --network lab-apps iot-lab-client sleep 120 | Out-Null

Check "I1 devices -> broker (mosquitto-lab:8883)"      "lab-devices" @("tcp","mosquitto-lab","8883") $true
Check "I2 apps -> broker (mosquitto-lab:8883)"         "lab-apps"    @("tcp","mosquitto-lab","8883") $true
Check "I3 devices -> internet (1.1.1.1:443)"           "lab-devices" @("tcp","1.1.1.1","443")        $false
Check "I4 apps -> internet (1.1.1.1:443)"              "lab-apps"    @("tcp","1.1.1.1","443")        $false
Check "I5 devices -> host published port (192.168.56.1)" "lab-devices" @("tcp","192.168.56.1","8883") $false
Check "I6 devices -> apps container (probe-apps)"      "lab-devices" @("dns","probe-apps")           $false
Check "C1 CONTROL default bridge -> internet (1.1.1.1:443)" "bridge" @("tcp","1.1.1.1","443")        $true

docker rm -f probe-apps | Out-Null