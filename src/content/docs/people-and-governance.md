---
title: Human resources required
description: Human resources required, and data governance and consent
---

You need two people. Most teams finish the integration in about two days. Budget one day to a week per person.

1. A DevOps or IT person for server setup. Comfortable setting up a Linux server on AWS, Azure, or GCP, configuring a load balancer, and managing SSH access.
2. A backend developer for the EHR integration. They map your EHR's data to the HEARTS360 format and set up the automated file transfer. Documentation and a translation script are in the GitHub repo.

## Data governance and consent

Patient data moves from your EHR into the toolkit. The country needs a legal basis for this.

1. Legal authority to process patient data in the toolkit.
2. A data sharing agreement between each EHR and the health office.
3. Anonymisation or pseudonymisation where the law requires it.

**See also:** [User access by location (teams)](../admin/user-access/)
