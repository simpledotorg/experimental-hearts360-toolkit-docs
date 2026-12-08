---
title: Data elements needed
description: Data elements needed
---

How data moves from the EHR to HEARTS360:

![How patient data flows through HEARTS360: patient-level data stays within the EHR environment, and aggregate data can be shared with the national dashboard. 1. Patient record in EHR. 2. Patient file: the EHR exports the data into a file (for example Excel or CSV) and sends it to HEARTS360 by SFTP or manual upload. 3. HEARTS360 Toolkit: runs within the EHR environment and separates the data into patient details (optional), patient ID (required, automatically hashed by HEARTS360) and clinical measurements (required, used to calculate indicators). 4. National dashboard (optional): receives aggregate data only, with no patient names, phone numbers or individual records.](../../assets/hearts360/patient-data-flow.png)

## Data elements needed

The EHR creates the patient file shown above ([view sample file](https://github.com/simpledotorg/h360tk_demo/tree/main/test_data)). The tables below define the fields required in that file.

### Patient details (recorded once)

| Data Point | How to Collect | Notes |
| --- | --- | --- |
| Patient ID | A unique ID for each patient. Any alphanumeric string, e.g. PH-00123. One ID per patient, the same across visits. | **Required.** Used to match visits to the right patient and avoid duplicates. |
| Registration Date | Date the patient was first registered. Accepts most date formats. Eg. DD/MM/YYYY, YYYY-MM-DD or with time. | If missing, the toolkit will use the Last Visit Date as a fallback. If both are missing, the patient record is skipped. |
| Patient Name | Full name as free text, e.g. Maria Santos. | Optional. Can be left out for privacy. The overdue list needs names to be useful. |
| Date of Birth | DD/MM/YYYY or YYYY-MM-DD. Age in whole years, e.g. 45, also works. | Optional |
| Gender | Free text, e.g. Male or Female. | Optional |
| Phone Number | Phone number as text, e.g. 09171234567. | Optional. The overdue list cannot call patients without a phone number. |
| Diagnosis | Use ICD codes. I10 for Hypertension and E11 for Diabetes. | **Required.** If a patient visit row does not have a diagnosis, it will be ignored. |
| Region | Level 1 geography. Free text. | Optional but recommended. Will fall back to the default otherwise. |
| District | Level 2 geography. Free text. | Optional but recommended. Will fall back to the default otherwise. |
| Facility | Level 3 geography, e.g. a primary care centre. Free text. | Optional but recommended. Will fall back to the default otherwise. |
| Sub Facility | Level 4 geography. e.g. a health and wellness clinic. Free text. | Optional. Leave blank if not used. |

### Geography levels

Your file can have as many geography levels as your EHR has, fewer or more than four. The table above shows the four default levels. Add one column to the file for each extra level, and add one line for that column to `HIERARCHY_LEVELS` in the upload script. Level 1 is the widest area, and the highest number is the place where patients are seen. Levels 1 to 5 have fixed names: Region, District, Facility, Sub-Facility and Village.

For example, a file with a Village column needs this fifth line:

```python
{'level': 5, 'column': ['Village'], 'display_name': 'Village', 'var_name': 'village', 'default': None},
```

See [Data Ingestion Script](../install/upload-patient-data/#data-ingestion-script) for the full setting.

### Visit records (one row per visit)

| Data Points | How to collect | Notes |
| --- | --- | --- |
| Last Visit Time | Date of the visit. Accepts most date formats. Eg. DD/MM/YYYY, YYYY-MM-DD or with time. | **Required.** Used as the visit date, and as a fallback for Registration Date. Rows without a valid date are skipped. |
| Systolic BP | Systolic blood pressure reading as a number. e.g. 128 | **Required** |
| Diastolic BP | Diastolic blood pressure reading as a number. E.g. 82 | **Required** |
| Blood Sugar Type | Type of test, e.g. fasting, random, hba1c. Free text. | **Required.** Defaults to random if a value is given with no type. |
| Blood Sugar Value | Blood sugar reading as a number. e.g. 110 | **Required.** |

**See also:** [Upload patient data: column names and date formats](../install/upload-patient-data/#data-ingestion-script)
