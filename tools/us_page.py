#!/usr/bin/env python3
"""Fetches the US page from its Apps Script data service and saves it as us/index.html."""
import re, sys, urllib.request
API = "https://script.google.com/macros/s/AKfycbxt2yXVnWtconpgiSPYgn366e0CruwO33deomQhDtT_6xDQuTwQZpgC1JFABz4j2-ctng/exec"
h = urllib.request.urlopen(urllib.request.Request(API + "?f=page", headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read().decode("utf-8")
if not h.startswith("<!DOCTYPE html>") or not h.rstrip().endswith("</html>") or len(h) < 80000 or "/*SNAP*/null" in h:
    sys.exit("Unexpected page, keeping the old one: " + h[:200])
new = ("const srv=async(fn,arg)=>{const U='" + API + "';"
       "const r=fn==='freeToday'?await fetch(U+'?f=today&city='+encodeURIComponent(arg)):await fetch(U,{method:'POST',body:JSON.stringify(arg)});"
       "if(!r.ok)throw new Error('HTTP '+r.status);return r.json()};\n")
h, n = re.subn(r"const srv=\(fn,arg\)=>.*?\n", lambda m: new, h, count=1)
if n != 1 or "google.script.run" in h: sys.exit("Server call not found")
if 'name="robots" content="noindex' not in h: sys.exit("noindex tag missing")
h = h.replace("<title>", '<link rel="icon" href="/favicon.svg"><title>', 1)
open("us/index.html", "w", encoding="utf-8").write(h)
print("saved", len(h))
