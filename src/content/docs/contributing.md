---
title: Contributing
description: Contributing
---

HEARTS360 is an open-source project. Contributions are welcome.

## How the codebase is structured

The core toolkit lives in [h360tk_grafana_core](https://github.com/simpledotorg/h360tk_grafana_core). It holds the dashboards, data storage, and processing logic, and publishes Docker images.

Country-specific repositories contain the ingestion script for that country's EHR format. They pull a pinned image from the core repo. This means countries get updates by updating the image version, not by modifying core code. The [h360tk_demo](https://github.com/simpledotorg/h360tk_demo) repository is the recommended starting point for new implementations.

## How to contribute

1. [Open an issue](https://github.com/simpledotorg/h360tk_grafana_core/issues) in the core repository describing what you want to change.
2. Fork the repository, make your changes, and open a pull request.
3. For changes specific to a country's ingestion script, open a pull request in that country's repository instead.
