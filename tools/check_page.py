import io, re, sys
from html.parser import HTMLParser
import esprima

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "param", "source", "track", "wbr"}


class Check(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack = []
        self.errors = []
        self.ids = {}

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if "id" in d:
            self.ids[d["id"]] = self.ids.get(d["id"], 0) + 1
        if tag in VOID:
            return
        self.stack.append((tag, self.getpos()))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append("stray </%s> at %s" % (tag, self.getpos()))
            return
        top, pos = self.stack.pop()
        if top != tag:
            self.errors.append("mismatch: <%s> at %s closed by </%s> at %s" % (top, pos, tag, self.getpos()))


def check(path):
    src = io.open(path, encoding="utf-8").read()
    p = Check()
    p.feed(src)
    if p.stack:
        p.errors.append("unclosed: " + ", ".join(t for t, _ in p.stack))
    dup = {k: v for k, v in p.ids.items() if v > 1}
    if dup:
        p.errors.append("duplicate ids: %s" % dup)

    scripts = re.findall(r"<script[^>]*>(.*?)</script>", src, re.S)
    print(f"{path}: {len(src)}자, script {len(scripts)}개, id {len(p.ids)}개")
    for i, js in enumerate(scripts):
        try:
            esprima.parseScript(js)
            print(f"  script[{i}] JS 문법 OK ({len(js)}자)")
        except Exception as e:
            p.errors.append("script[%d] JS 문법 오류: %s" % (i, e))
    for need in ("pickRow", "pickSection", "cardGrid", "modalBackdrop"):
        if need not in p.ids:
            p.errors.append("missing id: " + need)
    for txt in ("foot-inner", "privacy.html", "오늘뭐봐"):
        if txt not in src:
            p.errors.append("missing text: " + txt)
    for err in p.errors:
        print("  ✗", err)
    if not p.errors:
        print("  ✓ HTML/JS 검증 통과")
    return not p.errors


ok = True
for f in sys.argv[1:]:
    ok = check(f) and ok
sys.exit(0 if ok else 1)
