---
title: HEARTS360 Toolkit requirements
description: Minimum requirements to set up HEARTS360 dashboard
---

HEARTS360 is an open-source toolkit for hypertension and diabetes care. It reads data from your electronic health record (EHR) and shows it on simple dashboards.

This document lists the minimum a country needs to set one up. It covers the data, the infrastructure, and the people required.

The toolkit is built to be easy to integrate and get data flowing in 2 days or less.

## Demo access

| Service | URL | Username | Password |
| --- | --- | --- | --- |
| Dashboard | [https://demo.toolkit.hearts360.org/](https://demo.toolkit.hearts360.org/) | admin | Admin@Heart360 |
| File uploader | [https://upload.toolkit.hearts360.org/](https://upload.toolkit.hearts360.org/) | admin | admin |

If you don’t see data in the dashboard, upload a [sample file](https://github.com/simpledotorg/h360tk_demo/tree/main/test_data) and [refresh the dashboard](https://demo.toolkit.hearts360.org/d/heart360-admin-refresh/).

## What HEARTS360 gives you

The toolkit has three dashboards.

- Hypertension. Shows how many patients have their blood pressure under control.
- Diabetes. Shows how many patients have their blood sugar under control.
- Overdue patients. Lists patients who have missed a follow-up visit, so staff can call them back.

HEARTS360 can also combine reporting from several instances into one national dashboard. See the [national dashboard](../national-dashboard/) section below.

## How HEARTS360 toolkit works

![How the data flows: patient data stays at the EHR. The EHR system, run by the EHR vendor, stores patient records in the vendor's own database and sends a patient file on a schedule you choose, by FTP or SFTP. The toolkit (leaf node), run by the EHR, stores patient-level data from your EHR, shows local dashboards for hypertension and diabetes and creates aggregate data from patient data. Aggregate data goes on a schedule you choose to the optional national dashboard, run by the ministry, which shows aggregate data from multiple EHRs in one view with no patient names or contact details.](../../assets/hearts360/toolkit-data-flow.png)

The setup has two parts.

Each EHR runs its own copy of the toolkit on its own servers. This copy is called a leaf node. It stores patient-level data and shows its own dashboards. Patient data never leaves the EHR’s servers.

Several leaf nodes can send their summary numbers to one national dashboard, which engineering documents call the central node. It stores and shows counts and totals only. This part is optional and comes later.

**See also:** [Install a leaf node](../install/leaf-node/) · [Test a central node with sample data](../install/try-sample-data/)
