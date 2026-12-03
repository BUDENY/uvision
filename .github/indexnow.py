"""Tell IndexNow engines (Bing, Yandex, Seznam, Naver…) which voir.ma pages changed.

Usage: python3 .github/indexnow.py <old-commit> [<new-commit>]   (changed pages only)
       python3 .github/indexnow.py --all                         (every page in lastmod.json)
Changed = its entry in lastmod.json differs between the two commits. Add --dry-run to only print.
"""
import json, subprocess, sys, urllib.request

SITE, HOST = "https://voir.ma/", "voir.ma"
KEY = "65891b2678b1de5cb8c4b6204f6e4400"


def lastmod(rev):
    try:
        return json.loads(subprocess.run(["git", "show", f"{rev}:lastmod.json"], capture_output=True, check=True, text=True).stdout)
    except subprocess.CalledProcessError:
        return {}


args = [a for a in sys.argv[1:] if a != "--dry-run"]
if args == ["--all"]:
    slugs = sorted(json.load(open("lastmod.json")))
elif args:
    old, new = lastmod(args[0]), lastmod(args[1] if len(args) > 1 else "HEAD")
    slugs = sorted(s for s in new if new[s] != old.get(s))
else:
    sys.exit(__doc__)

urls = [SITE + s for s in slugs]
print(f"{len(urls)} changed page(s)", *urls, sep="\n")
if not urls or "--dry-run" in sys.argv:
    sys.exit(0)

body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"{SITE}{KEY}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", body, {"Content-Type": "application/json; charset=utf-8"})
with urllib.request.urlopen(req, timeout=30) as r:
    print("IndexNow HTTP", r.status)  # 200/202 = accepted; anything else raises
