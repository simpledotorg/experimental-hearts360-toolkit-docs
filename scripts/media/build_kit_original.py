#!/usr/bin/env python3
"""Build the 0.8.0 test kit: 3 batch folders of sample files, one tree branch per scenario.

  python3 -I build_kit.py TEMPLATE_LEAF_ZIP OUT_DIR
"""
import csv, io, json, sys, zipfile
from pathlib import Path

TEMPLATE, OUT = Path(sys.argv[1]), Path(sys.argv[2])
POP, SCR, COMBO = 'eligible_population_and_prevalence', 'screening_indicators', 'population_and_screening'
MONTHS = [f'2026-{m:02d}-01' for m in range(1, 12)]
SEP = '2026-09-01'  # the dashboard's latest month with the template EHR data
POP_KEYS = ['population.eligible_for_screening', 'population.htn_prevalence_pct']
SCR_KEYS = ['screening.screened', 'screening.raised_bp', 'screening.starter_medicine']

R = {  # scenario -> (code, region name)
    1: (100, 'S01 Mapped by the YAML'),
    2: (200, 'S02 New EHR, names match'),
    3: (300, 'S03 New EHR spells a city differently'),
    4: (400, 'S04 Files trimmed to EHR places'),
    5: (500, 'S05 New EHR joins, files updated'),
    7: (700, 'S07A One file sends a district and its province'),
    17: (1700, 'S07B Two files: districts and their province'),
    8: (800, 'S08 Two EHRs send the same clinic'),
    9: (900, 'S09 EHR sends screening'),
    11: (1100, 'S11 Population and screening spell a city differently'),
    12: (1200, 'S12 No screening data'),
    13: (1300, 'S13 Screening sends all three numbers'),
    14: (1400, 'S14 One file for population and screening'),
    15: (1500, 'S15 Prevalence sent as a fraction'),
    16: (1600, 'S16 Ministry sends only last month'),
}
# Places the population and screening files send under a ministry-style name, mapped by the YAML.
MAPPED = {101: (1, 'CITY OF NORTHTOWN', 'Northtown'), 201: (2, 'SOUTHPORT CITY', 'Southport'),
          301: (3, 'EASTVILLE CITY', 'Eastville'), 501: (5, 'GREENFIELD CITY', 'Greenfield')}


def csv_text(header, rows):
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\n').writerows([header, *rows])
    return buf.getvalue()


def write_zip(path, files):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, text in files.items():
            z.writestr(name, text)


def v3_zip(path, source, indicators, units, values):
    meta = {'import_export_version': 3, 'source_key': source,
            'source_h360tk_version': 'external', 'includeIndicators': sorted(indicators)}
    write_zip(path, {
        'metadata.json': json.dumps(meta, indent=2) + '\n',
        'orgunit.csv': csv_text(['id', 'name', 'level', 'parent_id'],
                                [(i, n, l, p or '') for i, n, l, p in units]),
        'indicators.csv': csv_text(['ref_month', 'org_unit_id', 'indicator_key', 'value'], values),
    })


def units_for(cities, region_values=()):
    """cities: [(scenario, id, name)] -> regions (level 1) + cities (level 2)."""
    regions = sorted({c[0] for c in cities} | set(region_values))
    return ([(R[r][0], R[r][1], 1, None) for r in regions]
            + [(cid, name, 2, R[r][0]) for r, cid, name in cities])


def population_zip(path, cities, adults=None, prevalence=None):
    adults, prevalence = adults or {}, prevalence or {}
    values = [(m, cid, k, v) for _, cid, _ in cities for m in MONTHS for k, v in
              (('population.eligible_for_screening', adults.get(cid, 10000)),
               ('population.htn_prevalence_pct', prevalence.get(cid, 30)))]
    v3_zip(path, POP, POP_KEYS, units_for(cities), values)


def screening_zip(path, cities, rows, region_rows=None):
    """rows: id -> [(month, key, value)]; region_rows: scenario -> [(month, key, value)]."""
    region_rows = region_rows or {}
    values = [(m, cid, k, v) for cid, rs in rows.items() for m, k, v in rs]
    values += [(m, R[r][0], k, v) for r, rs in region_rows.items() for m, k, v in rs]
    v3_zip(path, SCR, SCR_KEYS, units_for(cities, region_rows), values)


def two(screened=1000, raised=200, month=SEP):
    return [(month, 'screening.screened', screened), (month, 'screening.raised_bp', raised)]


with zipfile.ZipFile(TEMPLATE) as z:
    TMPL = {n: z.read(n).decode() for n in z.namelist() if n.startswith('HEART360_')}


def ehr_zip(path, source, clinics):
    """An EHR export (import version 1): one template clinic's rows for each test clinic."""
    units, ids, clinic_ids = [], {}, []
    def unit(name, level, parent):
        if (name, level, parent) not in ids:
            ids[(name, level, parent)] = len(ids) + 1
            units.append((ids[(name, level, parent)], name, level, parent or ''))
        return ids[(name, level, parent)]
    for r, city, clinic in clinics:
        clinic_ids.append(unit(clinic, 3, unit(city, 2, unit(R[r][1], 1, None))))
    files = {}
    for name, text in TMPL.items():
        rows = list(csv.reader(io.StringIO(text)))
        header, body = rows[0], rows[1:]
        col = header.index('org_unit_id')
        tmpl = [r for r in body if r[col] == '3']
        files[name] = csv_text(header, [r[:col] + [str(f)] + r[col + 1:] for f in clinic_ids for r in tmpl])
    files['orgunit.csv'] = csv_text(['id', 'name', 'level', 'parent_id'], units)
    files['metadata.json'] = json.dumps({'import_export_version': 1, 'source_key': source,
                                         'source_h360tk_version': 'test-kit', 'facility_count': len(clinic_ids)},
                                        indent=2) + '\n'
    write_zip(path, files)


B1, B2, B3 = OUT / 'Batch 1 - start here', OUT / 'Batch 2 - fixes', OUT / 'Batch 3 - broken YAML'
mapped = lambda *codes: [(MAPPED[c][0], c, MAPPED[c][1]) for c in codes]

# ---------- Population ----------
POP1 = mapped(101, 201, 301) + [
    (4, 401, 'Westbrook'), (4, 402, 'Farfield'), (7, 701, 'Ashford'), (7, 702, 'Bexley'),
    (17, 1701, 'Carlton'), (17, 1702, 'Dunmore'), (11, 1101, 'Lakeside'), (12, 1201, 'Brookfield'), (13, 1301, 'Meadowbrook'), (13, 1302, 'Oakdale'),
    (15, 1501, 'Stonebridge'), (16, 1601, 'Kingsport')]
POP2 = [c for c in POP1 if c[1] != 402] + mapped(501)      # Farfield out, Greenfield in
population_zip(B1 / f'{POP}.zip', POP1, prevalence={1501: 0.30})
population_zip(B2 / f'{POP}.zip', POP2, prevalence={1501: 0.30})
population_zip(B3 / f'{POP}.zip', POP2, adults={101: 12000}, prevalence={1501: 0.30})

# ---------- Screening ----------
three = lambda starter: two() + [(SEP, 'screening.starter_medicine', starter)]
ytd = [r for i in range(1, 10) for r in two(100 * i, 20 * i, f'2026-{i:02d}-01')]   # Jan-Sep, year to date
SCR1_CITIES = mapped(101, 201, 301) + [(4, 401, 'Westbrook'), (4, 402, 'Farfield'), (17, 1701, 'Carlton'),
                                       (17, 1702, 'Dunmore'), (11, 1101, 'LAKESIDE'), (13, 1301, 'Meadowbrook'),
                                       (13, 1302, 'Oakdale'), (16, 1601, 'Kingsport')]
SCR1_ROWS = {101: two(), 201: two(), 301: two(), 401: two(), 402: two(), 1701: two(), 1702: two(),
             1101: two(), 1301: three(50), 1302: three(0), 1601: ytd}
screening_zip(B1 / f'{SCR}.zip', SCR1_CITIES, SCR1_ROWS)
SCR2_CITIES = [c for c in SCR1_CITIES if c[1] != 402] + mapped(501)
SCR2_ROWS = {k: v for k, v in SCR1_ROWS.items() if k != 402} | {501: two(), 1601: two(100, 20)}  # Sep only
screening_zip(B2 / f'{SCR}.zip', SCR2_CITIES, SCR2_ROWS)

# ---------- Scenario 7: the same indicator at two levels ----------
# S07A: one file sends the province and its two districts.
v3_zip(B1 / 'screening_s07a.zip', 'screening_s07a', SCR_KEYS[:2],
       units_for([(7, 701, 'Ashford'), (7, 702, 'Bexley')]),
       [(m, i, k, v) for i, (sc, rb) in ((700, (2000, 400)), (701, (1000, 200)), (702, (1000, 200)))
        for m, k, v in two(sc, rb)])
# S07B: the main screening file sends the districts; this second file sends only their province.
v3_zip(B1 / 'screening_s07b.zip', 'screening_s07b', SCR_KEYS[:2],
       [(R[17][0], R[17][1], 1, None)], [(m, 1700, k, v) for m, k, v in two(2000, 400)])

# ---------- One file for population and screening (S14) ----------
values = [(m, 1401, k, v) for m in MONTHS for k, v in (('population.eligible_for_screening', 10000),
                                                       ('population.htn_prevalence_pct', 30))]
values += [(SEP, 1401, k, v) for _, k, v in two()]
v3_zip(B1 / f'{COMBO}.zip', COMBO, POP_KEYS + SCR_KEYS[:2],
       [(R[14][0], R[14][1], 1, None), (1401, 'Pinewood', 2, R[14][0])], values)

# ---------- EHRs ----------
ehr_zip(B1 / 'ehr_a.zip', 'ehr_a', [
    (1, 'Northtown', 'Northtown Clinic'), (2, 'Southport', 'Southport Clinic'),
    (3, 'EASTVILLE', 'Eastville Clinic'), (4, 'Westbrook', 'Westbrook Clinic'),
    (8, 'Hillcrest', 'Hillcrest Clinic'), (12, 'Brookfield', 'Brookfield Clinic'),
    (13, 'Meadowbrook', 'Meadowbrook Clinic')])
ehr_zip(B1 / 'ehr_b.zip', 'ehr_b', [(8, 'Hillcrest', 'Hillcrest Clinic')])
v3_zip(B1 / 'ehr_c.zip', 'ehr_c', ['screening.screened'],
       [(R[9][0], R[9][1], 1, None), (901, 'Rockford', 2, R[9][0])], [(SEP, 901, 'screening.screened', 1000)])
ehr_zip(B2 / 'ehr_d.zip', 'ehr_d', [(5, 'Greenfield', 'Greenfield Clinic')])

# ---------- Mapping files ----------
GROUPS = f'''# Only these sources may send these numbers. A file from any other source
# that sends one of them is refused (scenario 9).
restricted_indicator_groups:
  screening:
    indicators:
      - screening.screened
      - screening.raised_bp
      - screening.starter_medicine
    allowed_sources:
      - {SCR}
      - {COMBO}        # scenario 14: one file may send both
      - screening_s07a      # scenario 7
      - screening_s07b      # scenario 7

  population:
    indicators:
      - population.eligible_for_screening
      - population.htn_prevalence_pct
    allowed_sources:
      - {POP}
      - {COMBO}        # scenario 14
'''


def rule(code):
    r, ministry, name = MAPPED[code]
    return (f'    - sourceOrgUnitId: "{code}"   # "{ministry}" in the ministry files\n'
            f'      targetOrgUnitName: "{name}"\n'
            f'      targetOrgUnitHierarchy: ["{R[r][1]}"]\n')


def mapping(header, codes, extra_scr='', ehr=''):
    rules = ''.join(rule(c) for c in codes)
    return (f'{header}\n\n{GROUPS}\n'
            '# The population and screening files use ministry names and codes.\n'
            '# These rules put them on the names the EHRs use. There are no rules for the EHRs.\n'
            f'{POP}:\n  mappings:\n{rules}\n{SCR}:\n  mappings:\n{rules}{extra_scr}{ehr}')


S11_FIX = '''    # Scenario 11 fix: the screening file spells the city "LAKESIDE" (code 1101).
    - sourceOrgUnitId: "1101"
      targetOrgUnitName: "Lakeside"
      targetOrgUnitHierarchy: ["S11 Population and screening spell a city differently"]
'''
S03_FIX = '''
ehr_a:
  mappings:
    # Scenario 3 fix: this EHR spells the city "EASTVILLE".
    - sourceOrgUnitName: "EASTVILLE"
      targetOrgUnitName: "Eastville"
      targetOrgUnitHierarchy: ["S03 New EHR spells a city differently"]
'''
batch1 = mapping('# 0.8.0 test kit, batch 1.', [101, 201, 301])
batch2 = mapping('# 0.8.0 test kit, batch 2: batch 1, plus Greenfield (scenario 5) and the fixes for scenarios 3 and 11.',
                 [101, 201, 301, 501], S11_FIX, S03_FIX)
broken = batch2.replace('# 0.8.0 test kit, batch 2: batch 1, plus Greenfield (scenario 5) and the fixes for scenarios 3 and 11.',
                        '# 0.8.0 test kit, batch 3: the batch 2 file with one mistake. The last line is missing its "]".')
assert broken.endswith('"]\n')
broken = broken[:-2] + '\n'
for folder, text in ((B1, batch1), (B2, batch2), (B3, broken)):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'mapping.yaml').write_text(text)
print('built', OUT)
