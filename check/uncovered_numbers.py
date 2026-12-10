"""List numbers in the report sections and talk outline that no provenance claim's checked text covers."""
import os, re, sys, importlib.util
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("cn", os.path.join(ROOT, "provenance", "check_numbers.py"))
cn = importlib.util.module_from_spec(spec); sys.argv = ["x"]; spec.loader.exec_module(cn)
spans = {}
for c in cn.CLAIMS:
    for sec, frag in c["fn"]():
        t = cn.text(sec) if sec != "ablations" else cn.text("ablations")
        t2 = cn.norm_table(t) if "&" in frag else t
        i = t2.find(frag if "&" not in frag else cn.norm_table(frag))
        if i >= 0:
            spans.setdefault(sec, []).append((i, i + len(frag), t2 is not t))
NUM = re.compile(r"(?<![\w.\\{])(\d[\d,]*\.?\d*)")
for sec in cn.TEXT:
    t = cn.text(sec)
    tn = cn.norm_table(t)
    for m in NUM.finditer(t):
        v = m.group(1).rstrip(".,")
        if len(v.replace(",", "").replace(".", "")) < 2 and "." not in v:
            continue                                   # single digits: counts and labels
        a = m.start()
        covered = any(s <= a < e for s, e, isnorm in spans.get(sec, []) if not isnorm)
        if not covered:
            # table-normalised spans: map by searching the number's context in the normalised text
            ctx = t[max(0, a - 15): a + 15]
            covered = any(s <= tn.find(cn.norm_table(ctx)) + 15 < e for s, e, isnorm in spans.get(sec, []) if isnorm)
        if not covered:
            print(f"{sec:12s} {v:>10s}  ...{t[max(0, a - 60): a + 50]}...")
