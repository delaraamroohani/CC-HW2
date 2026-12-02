import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
from urllib.request import Request, urlopen

base = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")
N = 200


def nxt(_=None):
    req = Request(base + "/next", data=b"", method="POST")
    try:
        with urlopen(req, timeout=60) as r:
            return r.status, r.read().decode("utf-8")
    except HTTPError as e:
        return e.code, e.read().decode("utf-8")
    except OSError as e:
        return 0, str(e)


with ThreadPoolExecutor(max_workers=N) as pool:
    results = list(pool.map(nxt, range(N)))

names = [b for s, b in results if s == 200]
expected = {f"student-{i:03d}" for i in range(N)}
dups = {n: c for n, c in Counter(names).items() if c > 1}
problems = [(s, b) for s, b in results if s != 200]
final = nxt()
ok = not dups and set(names) == expected and not problems and final == (404, "empty")
print({"taken": len(names), "duplicates": dups,
       "missing": sorted(expected - set(names)),
       "non_200": problems, "final": final, "passed": ok})