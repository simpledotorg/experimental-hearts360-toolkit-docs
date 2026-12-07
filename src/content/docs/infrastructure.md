---
title: Infrastructure required for the toolkit at the EHR
description: Infrastructure required for the toolkit at the EHR
---

**See also:** For a central node, see [Install a central node](../install/central-node/).

Each EHR runs the toolkit on its own server. The toolkit is packaged with Docker and installs onto your server in one step, so you do not have to set up each piece separately. Here is what that server needs.

1. A Linux virtual machine, such as Amazon Linux 2023 or Ubuntu 22.04. Minimum size is 2 vCPU and 4 GB RAM, for example an AWS t3.medium.
2. Docker, Docker Compose, and git installed and working. Docker buildx version 0.17.0 or later. Most teams do not need Docker buildx. You only need it if you build the SFTP server yourself instead of using the packaged one.
3. SSH access for your team. The server reachable on ports 2121 and 8090 for file transfer.
4. A load balancer and DNS records for your two service URLs. Details below.

## Network and firewall rules

Set up your firewall so services can talk to each other while staying secure.

| Resource | Port | Access |
| --- | --- | --- |
| Load balancer | 80 / 443 | Public (0.0.0.0/0) |
| Server | 8080 and 3000 | Load balancer only |
| Server | 22 (SSH) | Your IT team and EHR system IP only |
| Server | 2121, 8090, 50000-50100 (FTP) | EHR system IP only |

## Load balancer

Route traffic by URL.

- upload.yourdomain.com forwards to port 8080, the upload service.
- dashboards.yourdomain.com forwards to port 3000, the Grafana dashboards.

## DNS records

Create two CNAME records with your DNS provider.

| Type | Host / Name | Points to |
| --- | --- | --- |
| CNAME | upload | Your load balancer DNS name |
| CNAME | dashboards | Your load balancer DNS name |

## Which repository to use:

Once the server is ready, choose the repository based on your role.

### [h360tk_demo](https://github.com/simpledotorg/h360tk_demo)

- Clone this to run the toolkit next to an EHR.

### [h360tk_central_dashboard](https://github.com/simpledotorg/h360tk_central_dashboard)

- Clone this to run the national dashboard.

### [h360tk_grafana_core](https://github.com/simpledotorg/h360tk_grafana_core) [not for deployment]

- RTSL maintains this. It holds the core code that is used by other 2 repos.

## Deploying the toolkit:

Clone your repository onto the server, fill in its settings, and start the containers. Docker downloads the software itself.

## User setup

For instructions on creating and managing user accounts, see the [User setup guide](https://rtsl.atlassian.net/wiki/x/AYDfBw).

**See also:** [Install a leaf node](../install/leaf-node/) · [User access by location (teams)](../admin/user-access/)
