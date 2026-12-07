#!/usr/bin/env python3
"""Build the scenario kit with neutral place names (Province C.., District C1.., Clinic C1-1..).

Reads build_kit_original.py (the 0.8.0 test-kit builder), swaps every place name for a neutral one and runs it.
  python3 -I build_neutral_kit.py            -> writes ./kit-neutral/{Batch 1 - start here, Batch 2 - fixes, Batch 3 - broken YAML}
Scenario -> province: S01 C, S02 D, S03 E, S04 F, S05 G, S07A H, S07B I, S08 J, S09 K, S11 L, S12 M, S13 N, S14 O, S15 P, S16 Q.
"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
src = (HERE / "build_kit_original.py").read_text()
R = [("S01 Mapped by the YAML", "Province C"), ("S02 New EHR, names match", "Province D"),
     ("S03 New EHR spells a city differently", "Province E"), ("S04 Files trimmed to EHR places", "Province F"),
     ("S05 New EHR joins, files updated", "Province G"), ("S07A One file sends a district and its province", "Province H"),
     ("S07B Two files: districts and their province", "Province I"), ("S08 Two EHRs send the same clinic", "Province J"),
     ("S09 EHR sends screening", "Province K"), ("S11 Population and screening spell a city differently", "Province L"),
     ("S12 No screening data", "Province M"), ("S13 Screening sends all three numbers", "Province N"),
     ("S14 One file for population and screening", "Province O"), ("S15 Prevalence sent as a fraction", "Province P"),
     ("S16 Ministry sends only last month", "Province Q")]
CL = [("Northtown Clinic", "Clinic C1-1"), ("Southport Clinic", "Clinic D1-1"), ("Eastville Clinic", "Clinic E1-1"),
      ("Westbrook Clinic", "Clinic F1-1"), ("Greenfield Clinic", "Clinic G1-1"), ("Hillcrest Clinic", "Clinic J1-1"),
      ("Brookfield Clinic", "Clinic M1-1"), ("Meadowbrook Clinic", "Clinic N1-1")]
CT = [("CITY OF NORTHTOWN", "DISTRICT C1"), ("SOUTHPORT CITY", "DISTRICT D1"), ("EASTVILLE CITY", "DISTRICT E1"),
      ("GREENFIELD CITY", "DISTRICT G1"), ("EASTVILLE", "DISTRICT E1"), ("LAKESIDE", "DISTRICT L1"),
      ("Northtown", "District C1"), ("Southport", "District D1"), ("Eastville", "District E1"), ("Greenfield", "District G1"),
      ("Westbrook", "District F1"), ("Farfield", "District F2"), ("Ashford", "District H1"), ("Bexley", "District H2"),
      ("Carlton", "District I1"), ("Dunmore", "District I2"), ("Lakeside", "District L1"), ("Brookfield", "District M1"),
      ("Meadowbrook", "District N1"), ("Oakdale", "District N2"), ("Stonebridge", "District P1"), ("Kingsport", "District Q1"),
      ("Rockford", "District K1"), ("Pinewood", "District O1"), ("Hillcrest", "District J1")]
for a, b in R + CL + CT:
    src = src.replace(a, b)
sys.argv = ["build", str(HERE / "kit-template/ehr_template.zip"), str(HERE / "kit-neutral")]
exec(compile(src, "build_kit_neutral", "exec"))
