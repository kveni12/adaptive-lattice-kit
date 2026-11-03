#!/usr/bin/env python3
"""Dump every sheet of an .ods file as rows (stdlib only). Usage: ods_dump.py FILE [max_rows]"""
import sys, zipfile
import xml.etree.ElementTree as ET

NS = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
      "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
      "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0"}
T = "{%s}" % NS["table"]
O = "{%s}" % NS["office"]

def cell_value(c):
    v = c.get(O + "value")
    if v is not None:
        return v
    return " ".join("".join(p.itertext()) for p in c.findall("text:p", NS))

def sheets(path):
    root = ET.fromstring(zipfile.ZipFile(path).read("content.xml"))
    for t in root.iter(T + "table"):
        rows = []
        for r in t.iter(T + "table-row"):
            rrep = min(int(r.get(T + "number-rows-repeated", "1")), 5)
            row = []
            for c in r:
                if c.tag not in (T + "table-cell", T + "covered-table-cell"):
                    continue
                rep = min(int(c.get(T + "number-columns-repeated", "1")), 200)
                row += [cell_value(c)] * rep
            while row and row[-1] == "":
                row.pop()
            for _ in range(rrep):
                rows.append(row)
        while rows and not rows[-1]:
            rows.pop()
        yield t.get(T + "name"), rows

if __name__ == "__main__":
    mx = int(sys.argv[2]) if len(sys.argv) > 2 else 15
    for name, rows in sheets(sys.argv[1]):
        print(f"=== sheet {name!r}: {len(rows)} rows, max {max((len(r) for r in rows), default=0)} cols")
        for r in rows[:mx]:
            print(r)
