"""Mutations of T-0076, each in a copy of the package. Usage: mutations.py <python>"""

import pathlib
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parents[4]
OUT, RT = "cantus/serve/_outbound.py", "cantus/serve/channels/_realtime.py"
GC, GI = "cantus/serve/channels/googlechat.py", "cantus/serve/channels/_googlechat_internals.py"
LINE, DIS, CLI = "cantus/serve/channels/line.py", "cantus/serve/channels/discord.py", "cantus/cli.py"
START = ["tests/serve/test_no_secret_in_messages.py"]
TOKENS = ["tests/serve/channels/test_outgoing_tokens.py"]
GATEWAY = ["tests/serve/channels/test_realtime_messages.py"]
GOOGLE = ["tests/serve/channels/test_googlechat_messages.py", "tests/serve/channels/test_googlechat_token_cache.py"]
M = [
    ("control", None, "", "", START + TOKENS + GATEWAY + GOOGLE),
    ("the command does not look first", CLI, "        http_client()\n    except RuntimeError", "        pass\n    except RuntimeError", START),
    ("status 3", CLI, 'error: {exc}", file=sys.stderr)\n        return 1\n\n    # serve() warns', 'error: {exc}", file=sys.stderr)\n        return 3\n\n    # serve() warns', START),
    ("raised inside except", OUT, "        problem = PROXY_SETTINGS\n", "        raise RuntimeError(PROXY_SETTINGS)\n", START),
    ("the text of an unforeseen error", OUT, "({type(error).__name__})", "({error})", START),
    ("Ctrl+C is taken for an error", OUT, "except Exception as error", "except BaseException as error", START),
    ("a certificate is called a proxy", OUT, "    except OSError:  # also ssl.SSLError, which can be a ValueError as well\n        problem = CERTIFICATES\n", "    except OSError:\n        problem = PROXY_SETTINGS\n", START),
    ("other words than the TUI", OUT, "the certificates cannot be loaded", "the certificates can not be loaded", START),
    ("no proxy from the environment", OUT, "AsyncClient(timeout=10.0)", "AsyncClient(timeout=10.0, trust_env=False)", START),
    ("the bot uses no proxy", RT, "max_size=_MAX_EVENT_BYTES) as ws", "max_size=_MAX_EVENT_BYTES, proxy=None) as ws", START),
    ("the text of an error in the log", RT, "error: %s\", _described(exc))", "error: %s\", exc)", GATEWAY),
    ("the phase is not looked at", RT, "if not self._connected and _is", "if _is", GATEWAY),
    ("the phase is not noted anew", RT, "        self._ready = False\n        self._connected = False\n\n        async with", "        self._ready = False\n\n        async with", GATEWAY),
    ("errno may be a text", RT, "if isinstance(exc.errno, int) else", "if exc.errno is not None else", GATEWAY),
    ("no numbers from asyncio's text", RT, 're.findall(r"\\[Errno (\\d+)\\]", str(exc))', "[]", GATEWAY),
    ("InvalidProxy unknown", RT, ' or type(exc).__name__ == "InvalidProxy"', "", GATEWAY),
    ("LINE's token not looked at", LINE, '        check_token(self._channel_access_token, "channel_line_access_token")\n', "", TOKENS),
    ("Discord's token not looked at", DIS, '            check_token(self._bot_token, "channel_discord_bot_token")\n', "", TOKENS),
    ("Discord's token looked at always", DIS, '        if "interaction" in message:\n', '        check_token(self._bot_token, "channel_discord_bot_token")\n        if "interaction" in message:\n', TOKENS),
    ("a space in front refused", OUT, "token == token.rstrip()", "token == token.strip()", TOKENS),
    ("a space at the end accepted", OUT, " and token == token.rstrip()", "", TOKENS),
    ("another time for a request", OUT, "timeout=10.0", "timeout=5.0", START),
    ("every address becomes a text", OUT, "return text if found else value", "return text", TOKENS),
    ("the filter is not set", OUT, '    logging.getLogger("httpx").addFilter(_HIDE_TOKENS)\n', "", TOKENS),
    ("only the path is looked at", OUT, r"https://api\.telegram\.org/(?:file/)?bot", "https://[^/]+/(?:file/)?bot", TOKENS),
    ("every address of Discord", OUT, "(?:interactions|webhooks)/[^/]+/)", "[a-z]+/[^/]+/)", TOKENS),
    ("no address of a file", OUT, "(?:file/)?bot", "bot", TOKENS),
    ("not the old name of Discord", OUT, "discord(?:app)?", "discord", TOKENS),
    ("only addresses with a version", OUT, "(?:v[0-9]+/)?", "v[0-9]+/", TOKENS),
    ("no address of a webhook", OUT, "(?:interactions|webhooks)", "interactions", TOKENS),
    ("Google's error as it is", GI, "            except (TransportError, ValueError) as error:\n                unreachable = type(error.__cause__ or error).__name__\n", "", GOOGLE),
    ("Google's answer about the account hidden", GI, "except (TransportError, ValueError) as error:", "except Exception as error:", GOOGLE),
    ("only a TransportError is replaced", GI, "except (TransportError, ValueError) as error:", "except TransportError as error:", GOOGLE),
    ("a query or a fragment accepted", GC, "(?:/[^?#@]*)?\"", "(?:[/?#][^@]*)?\"", GOOGLE),
    ("an at sign in the path accepted", GC, "(?:/[^?#@]*)?\"", "(?:/[^?#]*)?\"", GOOGLE),
    ("no white space after a port", GC, "[0-9]{1,5})[ \\t\\r\\n\\v\\f]*)?", "[0-9]{1,5}))?", GOOGLE),
    ("white space in the host accepted", GC, "[^\\[\\]:@/?#%\\s]+", "[^\\[\\]:@/?#%]+", GOOGLE),
    ("a percent sign in the host accepted", GC, "[^\\[\\]:@/?#%\\s]+", "[^\\[\\]:@/?#\\s]+", GOOGLE),
    ("more digits accepted", GC, "[0-9]{1,5}", "[0-9]{1,20}", GOOGLE),
    ("the emulator gets the option too", GC, ' or os.environ.get("PUBSUB_EMULATOR_HOST"):', ":", GOOGLE),
    ("the look for a proxy stays on", GC, '("grpc.enable_http_proxy", 0)', '("grpc.enable_http_proxy", 1)', GOOGLE),
    ("always without a proxy", GC, "        if not _grpc_cannot_use_the_proxy() or ", "        if False or ", GOOGLE),
    ("https_proxy looked at first", GC, '("grpc_proxy", "https_proxy", "http_proxy")', '("https_proxy", "grpc_proxy", "http_proxy")', GOOGLE),
    ("the library's options dropped", GC, "options = [*options, ", "options = [", GOOGLE),
    ("the account asks for a token", GC, "always_use_jwt_access=True", "always_use_jwt_access=False", GOOGLE),
    ("a warning at every try", GC, "            self._warned_about_the_proxy = True\n", "", GOOGLE),
    ("a port above 65535 accepted", GC, " or int(match[\"port\"] or 0) > 65535", "", GOOGLE),
    ("the case of http counts", GC, "    re.IGNORECASE,\n", "", GOOGLE),
]


def one(mutation):
    name, file, old, new, tests = mutation
    with tempfile.TemporaryDirectory() as folder:
        for part in ("cantus", "tests"):
            shutil.copytree(ROOT / part, pathlib.Path(folder, part), ignore=shutil.ignore_patterns("__pycache__"))
        if file:
            path = pathlib.Path(folder, file)
            text = path.read_text()
            assert text.count(old) == 1, (name, text.count(old))
            path.write_text(text.replace(old, new))
        done = subprocess.run(
            [sys.argv[1], "-m", "pytest", "-q", "-p", "no:cacheprovider", "-o", "addopts=", "--tb=line", "-x", *tests],
            cwd=folder, env={"PYTHONPATH": folder, "PATH": "/usr/bin:/bin"}, capture_output=True, text=True,
        )
    lines = done.stdout.splitlines()  # the first failure ends a run
    failed = [line.split("::")[1] for line in lines if line.startswith("FAILED")]
    verdict = "killed" if failed else "SURVIVED" if file else "passes"
    return f"{verdict:8} {name}: {done.stdout.strip().splitlines()[-1]}\n" + "".join(f"           {test[:230]}\n" for test in failed)


commit = subprocess.run(["git", "log", "-1", "--format=%h"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
print("commit", commit, "Python", subprocess.run([sys.argv[1], "-c", "import sys,httpx,websockets,grpc;print(sys.version.split()[0],'httpx',httpx.__version__,'websockets',websockets.__version__,'grpc',grpc.__version__)"], capture_output=True, text=True).stdout.strip())
with ThreadPoolExecutor(3) as pool:
    for text in pool.map(one, M):
        print(text, end="", flush=True)
