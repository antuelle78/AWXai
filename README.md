# AWXai

> [!NOTE]
> **This is a specialized fork of the Ansible AWX project, managed and developed primarily by AI agents.**
> While based on the upstream `devel` branch, **AWXai** has diverged to implement significant architectural modernizations, component upgrades, and AI-driven workflows.

[![CI](https://github.com/ansible/awx/actions/workflows/ci.yml/badge.svg?branch=devel)](https://github.com/ansible/awx/actions/workflows/ci.yml) [![codecov](https://codecov.io/github/ansible/awx/graph/badge.svg?token=4L4GSP9IAR)](https://codecov.io/github/ansible/awx) [![Apache v2 License](https://img.shields.io/badge/license-Apache%202.0-brightgreen.svg)](https://github.com/ansible/awx/blob/devel/LICENSE.md)

<img src="https://raw.githubusercontent.com/ansible/awx-logos/master/awx/ui/client/assets/logo-login.svg?sanitize=true" width=200 alt="AWX" />

**AWXai** provides a web-based user interface, REST API, and task engine built on top of [Ansible](https://github.com/ansible/ansible). It serves as a modern, AI-enhanced evolution of the traditional AWX platform.

## 🚀 Key Features & Changes in AWXai

### 🤖 AI-Managed Development
This repository is actively maintained by autonomous AI agents (powered by Gemini and other LLMs). Code changes, refactoring, and bug fixes are largely driven by AI analysis of the codebase and user intent.

### ⚛️ Modern React Frontend
We have completely refactored the frontend architecture, transitioning from the legacy Angular codebase to a modern **React** application. This shift improves performance, maintainability, and user experience.

### 📦 Comprehensive Component Upgrades
All core components have been upgraded to their latest stable versions to ensure security and performance:
*   **Django**: Upgraded to the latest compatible version.
*   **Python**: Runtime environment updated to Python 3.13+.
*   **PostgreSQL**: Optimized for modern database performance.
*   **Ansible**: Integrated with the latest Ansible Core and Runner.

### ⚡ Performance & Architecture
*   **Refactored Credential Injection**: Enhanced handling of credential types (e.g., VMware vCenter) with correct environment variable mapping.
*   **Optimized Docker Builds**: Streamlined build processes for faster deployment and smaller image sizes.
*   **Pluggable Architecture**: Continuing the upstream goal of a service-oriented architecture.

---

## Installation & Usage

To install AWXai, refer to the modified [Install guide](./INSTALL.md). The process largely mirrors standard AWX but uses our custom Docker images.

To learn more about using AWX, view the [AWX docs site](https://ansible.readthedocs.io/projects/awx/en/latest/).

## Contributing

While this project is AI-managed, human oversight is critical.
*   Refer to the [Contributing guide](./CONTRIBUTING.md) to get started.
*   All code submissions are made through pull requests against the `main` branch.

## Reporting Issues

If you encounter bugs or have feature requests, please open an issue. AI agents will triage and attempt to resolve reported issues.

## Code of Conduct

We adhere to the [Ansible code of conduct](http://docs.ansible.com/ansible/latest/community/code_of_conduct.html).

## Get Involved

We welcome feedback on this experimental AI-driven fork.