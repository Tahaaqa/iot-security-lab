#!/usr/bin/env python3
"""Network probe for isolation tests (runs inside a lab container)."""
import socket
import sys

mode = sys.argv[1]
try:
    if mode == "tcp":
        socket.create_connection((sys.argv[2], int(sys.argv[3])), timeout=4).close()
        print(f"CONNECTED {sys.argv[2]}:{sys.argv[3]}")
    elif mode == "dns":
        print(f"RESOLVED {sys.argv[2]} -> {socket.gethostbyname(sys.argv[2])}")
    sys.exit(0)
except Exception as e:
    print(f"FAILED {sys.argv[2]}: {type(e).__name__}")
    sys.exit(1)