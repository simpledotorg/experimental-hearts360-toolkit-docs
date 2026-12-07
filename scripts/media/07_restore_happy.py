#!/usr/bin/env python3
"""Put the test node back to the happy-flow state: fresh node, the happy-flow mapping.yaml and the four ORIGINAL zips
(not the augmented leaf zips), imported with the real Force import button."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib import *
reset_node(TMP / "mapping.happy.yaml"); clear_upload(); put_happy()
with sync_playwright() as p:
    b, ctx = browser(p, scale=1); page = ctx.new_page(); login(page)
    print("runs:", force_import(page, nochange=60, quiet=10)); print(monitoring_rows()); b.close()
