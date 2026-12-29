#!/bin/sh
# usage: run-linux.sh <image> <python of the build in the image> <label>
# The image has Python with `cryptography` for the harness, and the build in an environment of its own.
# No network: an address of a documentation network (192.0.2.10) is put on the loopback interface of the container,
# and `class.test` leads to it. So "another computer" is tried without one byte leaving the container.
here=$(cd "$(dirname "$0")" && pwd)
exec docker run --rm --network none --cap-add NET_ADMIN --sysctl net.ipv6.conf.all.disable_ipv6=0 \
  --sysctl net.ipv6.conf.lo.disable_ipv6=0 --add-host class.test:192.0.2.10 -v "$here:/probe:ro" "$1" sh -c "
python - <<'P'
import fcntl, socket, struct
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # SIOCSIFADDR: ip(8) is not in the image
fcntl.ioctl(s, 0x8916, struct.pack('16sH2s4s8s', b'lo:1', 2, b'', socket.inet_aton('192.0.2.10'), b''))
P
python /probe/probe.py $2 $3 --remote 192.0.2.10 class.test"
