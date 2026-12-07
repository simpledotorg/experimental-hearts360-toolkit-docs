#!/usr/bin/env python3
"""Re-checks the behaviours listed in site-plan.json 'verify_on_final_build'. Writes _tmp/verify-results.json.
Each test starts from a fresh node (the node's reset script), uses the real Force import button, and reads the result
from the database and the monitoring page. Restores the happy-flow node at the end (see 07_restore_happy.py).
Usage: python3 06_verify.py [test ...]   tests: b3 b4 b5 b6 b8 v2 v4 v5"""
import sys, pathlib, json, zipfile, csv, io
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib import *
REPRO = pathlib.Path(os.environ.get("H360_REPRO_FILES", HERE / "repro-files"))
HAPPY_MAP = TMP / "mapping.happy.yaml"
R = {}

def patients():
    return sql("select coalesce(sum(cumulative_number_of_patients),0) from heart360tk_reporting.heart360_patients_registered where ref_month=(select max(ref_month) from heart360tk_reporting.heart360_patients_registered)")
def scr_metrics():
    return metric_count("screening.%")
def st():
    return monitoring_rows()

def fresh():
    reset_node(HAPPY_MAP); clear_upload()

def imp(page, **kw):
    return force_import(page, nochange=kw.get("nochange", 40), quiet=8)

def session(p):
    b, ctx = browser(p, scale=1); page = ctx.new_page(); login(page); return b, page

def pause(src, v=True):
    sql(f"update heart360tk_reporting.import_source_control set is_paused={'true' if v else 'false'} where source_key='{src}'")

def t_b3(p):
    fresh(); d = REPRO / "B3 - one refused file wipes data"
    put(d / "1 - copy first/ehr_old_a3.zip", d / "1 - copy first/screening_indicators.zip")
    b, page = session(p)
    imp(page); R["b3_start"] = {"patients": patients(), "screening_rows": scr_metrics(), "sources": st()}
    pause("ehr_old_a3"); put(d / "2 - then replace with this/screening_indicators.zip")
    imp(page); R["b3_run1"] = {"patients": patients(), "screening_rows": scr_metrics(), "sources": st(), "log": last_runs(3)}
    imp(page, nochange=30); R["b3_run2"] = {"patients": patients(), "screening_rows": scr_metrics(), "sources": st(), "log": last_runs(3)}
    # v4 case: an EHR zip that fails after earlier data (corrupt orgunit.csv)
    pause("ehr_old_a3", False)
    edit_zip(d / "1 - copy first/ehr_old_a3.zip", UPLOAD / "ehr_old_a3.zip", lambda n, x: None if n == "orgunit.csv" else x)
    imp(page); R["v4_ehr_fails"] = {"patients": patients(), "sources": st(), "log": last_runs(3)}
    b.close()

def t_b4(p):
    fresh(); d = REPRO / "B4 - first new file wipes older EHR data"
    put(d / "1 - copy first/ehr_old_a3.zip", d / "1 - copy first/ehr_old_b3.zip")
    b, page = session(p)
    imp(page); R["b4_start"] = {"patients": patients(), "sources": st()}
    pause("ehr_old_a3"); (UPLOAD / "ehr_old_b3.zip").unlink()
    put(REPRO / "B3 - one refused file wipes data/1 - copy first/screening_indicators.zip")
    imp(page); R["b4_after"] = {"patients": patients(), "sources": st(), "log": last_runs(4)}
    b.close()

def t_b5(p):
    fresh(); d = REPRO / "B5 - purging population removes patients"
    put(d / "ehr_old_a3.zip", d / "eligible_population_and_prevelance.zip")
    b, page = session(p)
    imp(page); R["b5_start"] = {"patients": patients(), "sources": st(), "log": last_runs(3)}
    sql("select heart360tk_reporting.delete_leaf_node_data(ARRAY['eligible_population_and_prevelance'], TRUE, FALSE)")
    R["b5_after_purge"] = {"patients": patients(), "sources": st()}
    b.close()

def t_b6(p):
    fresh(); d = REPRO / "B6 - listed place blocks the EHR"
    put(d / "ehr_old_a3.zip", d / "eligible_population_and_prevelance.zip")
    b, page = session(p)
    imp(page); R["b6"] = {"patients": patients(), "sources": st(), "log": last_runs(3)}
    b.close()

def t_b8(p):
    fresh(); d = REPRO / "B8 - restricted number refuses whole file"
    put(d / "ehr_new_a2.zip")
    b, page = session(p)
    imp(page); R["b8"] = {"sources": st(), "log": last_runs(3), "metrics": sql("select indicator_key, count(*) from heart360tk_reporting.indicator_metrics group by 1")}
    b.close()

def happy_load(page):
    put_happy(); imp(page)

def t_v2(p):
    fresh(); b, page = session(p); happy_load(page)
    R["v2_start"] = {"screening_rows": scr_metrics(), "sources": st()}
    txt = MAPPING.read_text()
    new = txt.replace("    allowed_sources:\n      - screening_indicators\n", "    allowed_sources:\n      - some_other_source\n")
    assert new != txt
    MAPPING.write_text(new)
    imp(page, nochange=45)
    R["v2_after_remove"] = {"screening_rows": scr_metrics(), "sources": st(), "log": last_runs(5)}
    # a second Force import, in case the first only re-read the mapping
    imp(page, nochange=30)
    R["v2_after_second_import"] = {"screening_rows": scr_metrics(), "sources": st(), "log": last_runs(5)}
    mon_page(page); R["v2_table"] = page.locator("table.h3ds-table").inner_text()
    MAPPING.write_text(txt); b.close()

def t_v5(p):
    fresh(); b, page = session(p); happy_load(page)
    base = HAPPY / "Step 3 - screening file/screening_indicators.zip"
    R["v5_start"] = {"screening_rows": scr_metrics()}
    def ver1(n, d):
        if n == "metadata.json":
            m = json.loads(d); m["import_export_version"] = 1; return json.dumps(m).encode()
        return d
    edit_zip(base, UPLOAD / "screening_indicators.zip", ver1)
    imp(page); R["v5_version1"] = {"screening_rows": scr_metrics(), "sources": st(), "log": last_runs(2)}
    def typo(n, d):
        if n == "indicators.csv": return d.replace(b"screening.screened", b"screening.screend")
        if n == "metadata.json": return d.replace(b"screening.screened", b"screening.screend")
        return d
    edit_zip(base, UPLOAD / "screening_indicators.zip", typo)
    imp(page); R["v5_typo_key_everywhere"] = {"screening_rows": scr_metrics(), "sources": st(), "log": last_runs(2),
        "keys": sql("select indicator_key, count(*) from heart360tk_reporting.indicator_metrics where indicator_key like 'screening.%' group by 1")}
    def typo_rows(n, d):
        if n == "indicators.csv": return d.replace(b"screening.screened", b"screening.screend")
        return d
    edit_zip(base, UPLOAD / "screening_indicators.zip", typo_rows)
    imp(page); R["v5_typo_key_rows_only"] = {"screening_rows": scr_metrics(), "sources": st(), "log": last_runs(2),
        "keys": sql("select indicator_key, count(*) from heart360tk_reporting.indicator_metrics where indicator_key like 'screening.%' group by 1")}
    b.close()

def t_v4(p):
    """What happens to earlier numbers when a new zip fails: (a) an EHR zip fails, (b) a v3 zip fails while another v3 source exists."""
    d3 = REPRO / "B3 - one refused file wipes data"; d5 = REPRO / "B5 - purging population removes patients"
    fresh()
    put(d3 / "1 - copy first/ehr_old_a3.zip", d5 / "eligible_population_and_prevelance.zip")
    b, page = session(p)
    imp(page); R["v4a_start"] = {"patients": patients(), "pop_rows": metric_count("population.%"), "sources": st()}
    edit_zip(d3 / "1 - copy first/ehr_old_a3.zip", UPLOAD / "ehr_old_a3.zip", lambda n, x: None if n == "orgunit.csv" else x)
    imp(page); R["v4a_ehr_fails"] = {"patients": patients(), "pop_rows": metric_count("population.%"), "sources": st(), "log": last_runs(2)}
    imp(page, nochange=25); R["v4a_ehr_fails_second_run"] = {"patients": patients(), "sources": st()}
    b.close()
    fresh()
    put(d3 / "1 - copy first/ehr_old_a3.zip", d5 / "eligible_population_and_prevelance.zip", d3 / "1 - copy first/screening_indicators.zip")
    b, page = session(p)
    imp(page)
    # first screening file is itself refused in this repro (keys not listed); use the later, accepted copy of the same source
    R["v4b_start"] = {"patients": patients(), "pop_rows": metric_count("population.%"), "scr_rows": scr_metrics(), "sources": st(), "log": last_runs(3)}
    put(d3 / "2 - then replace with this/screening_indicators.zip")
    imp(page); imp(page, nochange=25)
    R["v4b_after_refused_v3"] = {"patients": patients(), "pop_rows": metric_count("population.%"), "scr_rows": scr_metrics(), "sources": st(), "log": last_runs(3)}
    b.close()

TESTS = {"v4": t_v4, "b3": t_b3, "b4": t_b4, "b5": t_b5, "b6": t_b6, "b8": t_b8, "v2": t_v2, "v5": t_v5}
if __name__ == "__main__":
    want = sys.argv[1:] or list(TESTS)
    with sync_playwright() as p:
        for t in want:
            try:
                TESTS[t](p)
            except Exception as e:
                R[f"{t}_ERROR"] = repr(e)
            print(t, "done", flush=True)
            (TMP / "verify-results.json").write_text(json.dumps(R, indent=1))
