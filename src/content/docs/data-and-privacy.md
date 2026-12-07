---
title: Data and patient privacy
description: Data and patient privacy
---

Data stays in the country. One part of the toolkit runs on servers the EHR system manages. The national dashboard part of the toolkit runs on servers the country manages, usually inside the health department or a government-approved cloud.

## Patient identifiable information

The toolkit only needs a unique patient ID to work. Everything else is optional depending on which features you use.

### Patient ID

One unique ID per patient is required. The toolkit uses it to match visits to the right patient and avoid counting the same visit or registration twice. The ID is anonymised using SHA-256 hashing before it is stored or sent anywhere.

### Name, phone, address, and other PII like insurance number

These fields are only needed if you use the overdue patient list. If you do not use that feature, leave them out of the import entirely. The dashboards will work without them.

### Age and gender

Include date of birth (or age) and gender if you want age- and gender-based breakdowns.

**See also:** [Upload patient data](../install/upload-patient-data/)
