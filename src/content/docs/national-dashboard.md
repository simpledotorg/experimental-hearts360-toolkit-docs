---
title: National dashboard
description: National dashboard
---

The local instance of HEARTS360 Toolkit stores aggregate numbers in a summary table on the local server. Only the aggregate numbers are sent to the national dashboard. No patient information is included.

The two files below show the difference.

![What is in each file? File 1, the patient file, is built by the EHR team and contains patient-level data from your EHR, such as patient ID, visit date, BP and name. It is uploaded to the local toolkit and does not go to the national dashboard. File 2, the summary zip, is built by the toolkit and contains aggregate data, such as counts by facility and month. It can be sent to the national dashboard, and only this file can be sent (optional).](../../assets/hearts360/patient-file-vs-summary-file.png)

## Who does what

![Who does what? Follow these steps to set up the toolkit. EHR developer: 1. Install the toolkit. 2. Set up the patient file upload. 3. Match your column names. 4. Configure aggregate data sending (optional). 5. Check it works. Central admin: 1. Install the national dashboard. 2. Create a login for each EHR. 3. Set up aggregate data import. 4. Check it works. The central admin gives the EHR a server address, folder name, login and EHR name.](../../assets/hearts360/who-does-what.png)

---

The national dashboard combines aggregate data from multiple EHRs. It provides a wider view across a state or country.

The national dashboard is optional. Set up the individual EHR dashboards first.

## EHR developer

1. Configure the leaf node to send aggregate data. Set the destination, schedule, and unique name provided by the central admin.
2. Allow the outbound connection. Allow the leaf node to connect to the national dashboard using the address and port provided by the central admin.

## Central admin

1. Install the national dashboard.
2. Create an upload location for each EHR. Give each EHR its own login, folder, and unique name.
3. Configure aggregate data import. Set the central node to check for new files after EHRs send them.

## Setting up the central server

Install the national dashboard on a Linux server with Docker and an SFTP location that each EHR can reach.

For server sizing, network rules, and installation steps, see the [national dashboard server setup guide](https://docs.google.com/document/d/1UROx8hgvoqRh4cuWx2HS44zScEPEHm3k/edit).

**See also:** [Install a central node](../install/central-node/) · [Add and manage data sources](../admin/data-sources/) · [Send data to a national dashboard](../send-data/)
