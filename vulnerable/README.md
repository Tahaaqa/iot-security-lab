# Vulnerable architecture (lab only)

The weak account file is not versioned. Recreate it with:

    docker run --rm -v "${PWD}\vulnerable\mosquitto\config:/work" eclipse-mosquitto:2.0 mosquitto_passwd -b -c /work/passwd admin admin
    docker run --rm -v "${PWD}\vulnerable\mosquitto\config:/work" eclipse-mosquitto:2.0 chmod 644 /work/passwd

Start: `docker compose -f vulnerable/docker-compose.yml up -d`
Requires the VirtualBox host-only network (192.168.56.1) to be active.
