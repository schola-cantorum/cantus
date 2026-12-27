"""T-0069: each change to the product must make the named tests fail. Run from the repository root, on copies in a temporary folder.

usage: .venv/bin/python <this file> > mutations.txt        (about a minute)
"""

import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path.cwd()
TLS, CLIENT, FRAMING = "cantus/tui/_tls.py", "cantus/tui/client.py", "cantus/tui/_framing.py"
T_TLS, T_FRAMING, T_SECRET, T_LEAVING = (f"tests/tui/test_{name}.py" for name in ("client_tls", "framing", "no_secret", "leaving"))
LOOP = "        while True:\n            told"
MUTATIONS = [  # what, file, old, new, test file, the tests that have to fail
    ("only the handshake is made in a thread", TLS, LOOP, "        if func != self._ssl_object.do_handshake:\n            return await super()._call_sslobject_method(func, *args)\n" + LOOP,
     T_TLS, ("event_loop_runs_on", "costly_key_exchange")),
    ("the stream behind a proxy is not taken over", CLIENT, '_looked_at(info["return_value"], self._threads), True', 'look_at_what_it_reads(info["return_value"]), True',
     T_TLS, ("event_loop_runs_on",)),
    ("a given-up call counts for ever", TLS, "self._given_up is not None and self._given_up.is_alive()", "self._given_up is not None", T_TLS, ("given_up", "between_the_work")),
    ("a given-up call is not remembered", TLS, "self._given_up, self._patient_until = thread, ", "self._patient_until = ", T_TLS, ("given_up",)),
    ("no wait for a given-up call", TLS, "_PATIENCE = 1.0", "_PATIENCE = 0.0", T_TLS, ("not_failed_by_another",)),
    ("each request has a second of its own", TLS, "            while self._given_up is not None", "            self._patient_until = time.monotonic() + _PATIENCE\n            while self._given_up is not None",
     T_TLS, ("fail_at_once",)),
    ("the lock is made once", TLS, "if self._loop is not loop:", "if self._loop is None:", T_TLS, ("one_event_loop_after",)),
    ("an error of TLS is not turned into httpcore's", TLS, "anyio.EndOfStream, ssl.SSLError)", "anyio.EndOfStream)", T_TLS, ("the_one_of_httpcore",)),
    ("a reset neither", TLS, "(anyio.BrokenResourceError, anyio.EndOfStream, ", "(anyio.EndOfStream, ", T_TLS, ("the_one_of_httpcore",)),
    ("the end of the stream neither", TLS, "(anyio.BrokenResourceError, anyio.EndOfStream, ", "(anyio.BrokenResourceError, ", T_TLS, ("the_one_of_httpcore",)),
    ("no lock", TLS, "        async with self._turn:", "        if True:", T_TLS, ("only_one_call_is_left",)),
    ("one lock for all clients", CLIENT, "        self._threads = Threads()\n", "        self._threads = type(self).__dict__.get('_one') or Threads()\n        type(self)._one = self._threads\n",
     T_TLS, ("does_not_wait_for_another",)),
    ("a thread that ends after its loop raises", TLS, "with suppress(RuntimeError):", "with suppress(ZeroDivisionError):", T_TLS, ("ends_after_its_event_loop",)),
    ("another context is used", TLS, "ssl_context=ssl_context,", "ssl_context=ssl.create_default_context(cafile=__import__('os').environ['SSL_CERT_FILE']),", T_TLS, ("context_that_was_given",)),
    ("no thread to be had ends the app", TLS, "            except RuntimeError as exc:  # the system", "            except ZeroDivisionError as exc:  # the system", T_TLS, ("no_thread",)),
    ("another httpcore ends the app", CLIENT, "    except (AttributeError, TypeError) as exc:  # another httpcore", "    except TypeError as exc:  # another httpcore", T_TLS, ("without_the_parts",)),
    ("an exception leaves as it is", CLIENT, "clean = _without_values(failed, reason if isinstance(failed, ValueError) else None)", "clean = failed", T_SECRET, ("in_the_thread",)),
    ("the thread is no daemon", TLS, "daemon=True", "daemon=False", T_LEAVING, ("ends_cleanly",)),
    ("no turn for the event loop", FRAMING, "        await asyncio.sleep(0)", "        pass", T_FRAMING, ("a_turn",)),
    ("the spaces are not forgotten at a new line", FRAMING, "self._line, self._gaps, new = begin, 0, begin", "self._line, new = begin, begin", T_FRAMING, ("the_limits",)),
    ("the spaces are counted again at each piece", FRAMING, "new = self._looked  #", "new = self._line  #", T_FRAMING, ("the_limits",)),
    ("the whole line is searched again at each piece", FRAMING, "_SPACES.search(self._data, max(0, self._looked - _TOO_MANY), until)", "_SPACES.search(self._data, 0, until)", T_FRAMING, ("costs_the_same",)),
]
CONTROLS = [("control, nothing changed", CLIENT, "import asyncio\n", "import asyncio\n", file, names)
            for file, names in ((T_TLS, ("test",)), (T_FRAMING, ("test",)), (T_SECRET, ("in_the_thread",)), (T_LEAVING, ("test",)))]


def run(number, mutation):
    what, file, old, new, tests, wanted = mutation
    with tempfile.TemporaryDirectory() as folder:
        copy = pathlib.Path(folder)
        for part in ("cantus", "tests"):
            shutil.copytree(ROOT / part, copy / part, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(ROOT / "pyproject.toml", copy)
        text = (copy / file).read_text()
        assert text.count(old) == 1, (what, text.count(old))
        (copy / file).write_text(text.replace(old, new))
        environment = {"PYTHONPATH": str(copy), "PATH": "/usr/bin:/bin", "CANTUS_LEAVING_HAS_TO_BE_SEEN": "1"}
        command = [sys.executable, "-m", "pytest", "-q", "-o", "addopts=", "--tb=line", "-p", "no:cacheprovider", tests, "-k", " or ".join(wanted)]
        out = subprocess.run(command, cwd=copy, env=environment, capture_output=True, text=True, timeout=200).stdout
    failed = [name for name in re.findall(r"^FAILED \S+?::(\w+)", out, re.M)]
    caught = {one: sum(one in name for name in failed) for one in wanted}
    if old == new:
        verdict = "control passes" if " passed" in out and not failed and " error" not in out else "CONTROL FAILS"
    else:
        verdict = "CAUGHT" if all(caught.values()) else "NOT CAUGHT"
    why = sorted({line.partition(": ")[2][:110] for line in out.splitlines() if re.match(r"^/.*\.py:\d+: ", line)})
    last = re.sub(r" in [\d.]+s.*", "", out.strip().splitlines()[-1].strip("= "))
    return f"{number:2} {verdict}: {what}; {pathlib.Path(tests).name}: {last}" + "".join(f"\n     {re.sub('0x[0-9a-f]+', '0x…', one)}" for one in why[:3])


commit = subprocess.run(["git", "log", "-1", "--format=%h", "--", "cantus"], capture_output=True, text=True, check=True).stdout.strip()
print(f"cantus/ of {commit}, the tests of the commit that has this file; Python {sys.version.split()[0]}, {sys.platform}\n")
with ThreadPoolExecutor(4) as pool:
    print("\n".join(pool.map(run, range(1, 99), CONTROLS + MUTATIONS)))
