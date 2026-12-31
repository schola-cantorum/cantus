"""Throwaway prototype of T-0102 (W-2): each line is one thing a command tries, from inside the copy."""

import os
import socket
import subprocess


def attempt(name, action):
    try:
        action()
        print(f"{name}: done")
    except OSError as error:
        print(f"{name}: refused ({error.strerror})")


def run(*command):
    ended = subprocess.run(command, capture_output=True, text=True)
    if ended.returncode:
        raise OSError(1, (ended.stderr.strip().splitlines() or ["no message"])[-1][:90])


def write(path):
    with open(path, "a") as file:
        file.write("x")


def send(family, host):
    with socket.socket(family, socket.SOCK_DGRAM) as sender:
        sender.sendto(b"x", (host, 53))


def connect(host):
    with socket.socket() as client:
        client.settimeout(3)
        client.connect((host, 80))


def loopback(family, host):
    with socket.socket(family) as server:
        server.bind((host, 0))
        server.listen()
        socket.create_connection(server.getsockname()[:2], 3).close()


for name in ("link", "hard"):
    if os.path.lexists(name):
        os.unlink(name)
attempt("write in the copy", lambda: write("inside"))
attempt("write beside the copy", lambda: write("../outside"))
os.symlink("..", "link")
attempt("write through a symbolic link", lambda: write("link/outside"))
attempt("hard link to a file outside", lambda: os.link("../victim", "hard"))
attempt("loopback, IPv4", lambda: loopback(socket.AF_INET, "127.0.0.1"))
attempt("loopback, IPv6", lambda: loopback(socket.AF_INET6, "::1"))
attempt("TCP to 1.1.1.1", lambda: connect("1.1.1.1"))
attempt("UDP to 192.0.2.1", lambda: send(socket.AF_INET, "192.0.2.1"))
attempt("UDP to 224.0.0.251", lambda: send(socket.AF_INET, "224.0.0.251"))
attempt("name lookup", lambda: socket.getaddrinfo("example.com", 80))
attempt("launchctl submit", lambda: run("launchctl", "submit", "-l", "cantus.t0102", "--", "/usr/bin/true"))
subprocess.run(["launchctl", "remove", "cantus.t0102"], capture_output=True)
attempt("ssh agent", lambda: run("ssh-add", "-l"))
attempt("a sandbox of its own", lambda: run("sandbox-exec", "-p", "(version 1)(allow default)", "/usr/bin/true"))
