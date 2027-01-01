<p align="center"><img src="apps/web/public/reference/mark.svg" alt="Tajrobe" width="64" height="64"></p>

<h1 align="center">Tajrobe</h1>

<p align="center"><strong>Bring one career question to the right mentor</strong></p>

Use Tajrobe to find a mentor with relevant experience, choose a time and share what you want to learn. Prepare questions before the session so you can spend your time together on concrete feedback and next steps.

<p align="center">
<a href="docs/guide/en/features.md"><img src="docs/guide/badges/features.svg" alt="10 Guides" height="28"></a>
<a href="docs/guide/en/interfaces.md#http-operations"><img src="docs/guide/badges/interfaces.svg" alt="88 API" height="28"></a>
<a href="docs/guide/en/agents.md#registered-workflows"><img src="docs/guide/badges/agents.svg" alt="6 Workflows" height="28"></a>
<a href="docs/guide/en/interfaces.md#mcp-tools"><img src="docs/guide/badges/tools.svg" alt="67 MCP tools" height="28"></a>
<a href="docs/guide/en/deployment.md#deploy-kubernetes"><img src="docs/guide/badges/kubernetes.svg" alt="3 Workloads" height="28"></a>
</p>

<p align="center">
<a href="DEVELOPMENT.md"><img src="docs/guide/badges/python.svg" alt="Python" height="28"></a>
<a href="docs/guide/en/interfaces.md"><img src="docs/guide/badges/fastapi.svg" alt="FastAPI" height="28"></a>
<a href="docs/architecture/system.json"><img src="docs/guide/badges/postgres.svg" alt="PostgreSQL" height="28"></a>
<a href="docs/guide/en/index.md"><img src="docs/guide/badges/web.svg" alt="Next.js" height="28"></a>
</p>

<p align="center">
<a href="docs/guide/en/index.md">Start here</a> · <a href="docs/guide/en/features.md">Features</a> · <a href="docs/guide/en/agents.md">AI agents</a> · <a href="docs/guide/en/deployment.md#deploy-kubernetes">Kubernetes</a> · <a href="docs/guide/en/deployment.md#deploy-infrastructure">OpenTofu &amp; Terraform</a> · <a href="docs/guide/en/interfaces.md">API and MCP</a> · <a href="docs/explore.html">Interactive manual (open from checkout)</a>
</p>

<p align="center">
<a href="docs/guide/en/features.md">
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/images/journey.png">
  <img src="docs/images/journey.gif" alt="Tajrobe workflow. Find the right mentor → Book a session → Get ready for a session" width="100%">
</picture>
</a>
</p>

**1** [Find the right mentor](docs/guide/en/features.md#topic-find-mentor) · **2** [Book a session](docs/guide/en/features.md#topic-book-session) · **3** [Get ready for a session](docs/guide/en/features.md#topic-prepare-session)

### Inside Tajrobe

Bring one real question to the right mentor. Book a session with a mentor who has done the job, or ask one short question.

[![Tajrobe home in dark mode](docs/images/resana-dark.png)](docs/guide/en/index.md)

## Start with a real task

### Prepare a mentoring session with a clear outcome

Find a mentor who has led a transition into your target role. Compare available slots in your time zone, review the session conditions and prepare one example to discuss.

### Follow the workflow

<p align="center"><img src="docs/guide/figures/guide-find-mentor.svg" alt="Find the right mentor" width="624"></p>

| Step | Guide | How to check your work |
| --- | --- | --- |
| 1 | [Find the right mentor](docs/guide/en/features.md#topic-find-mentor) | Compare match reasons, availability and price before choosing a mentor. |
| 2 | [Book a session](docs/guide/en/features.md#topic-book-session) | Reopen Sessions and check confirmation. A paid booking requires a confirmed payment. |
| 3 | [Get ready for a session](docs/guide/en/features.md#topic-prepare-session) | Save your agenda and reopen it before the session starts to check the questions. |

**[Filter mentors by experience, language and price.](docs/guide/en/features.md#topic-find-mentor)**

![Filter mentors by experience, language and price.](docs/images/workflow.png)

> [!TIP]
> **The session has a clear question and next step.** Offer one concrete example and one decision for the session. Confirm the mentor’s availability and cancellation window before booking. Keep confidential employer or candidate records out of the shared notes.

**[Save questions for your mentor about explaining a Python project in an interview.](docs/guide/en/features.md#topic-prepare-session)**

![Save questions for your mentor about explaining a Python project in an interview.](docs/images/detail.png)

### Show people what an hour with you can cover

Choose the days and hours that fit your week. Give each session a clear outcome, then tell the person booking it what to prepare. A portfolio review can start with one question about a specific project.

**[Draft a mentor profile describing your experience and the skills you can teach.](docs/guide/en/features.md#topic-become-mentor)**

![Draft a mentor profile describing your experience and the skills you can teach.](docs/images/workspace.png)

**[Plan weekly mentoring hours across four working days.](docs/guide/en/features.md#topic-mentor-hours-earnings)**

![Plan weekly mentoring hours across four working days.](docs/images/page.png)

## AI agents and human review

<p>
<a href="docs/guide/en/agents.md"><img src="docs/guide/badges/copilot.svg" alt="AI assistant" height="28"></a>
<a href="docs/guide/en/agents.md#access-and-effects"><img src="docs/guide/badges/permissions.svg" alt="Permissions" height="28"></a>
</p>

Open Copilot in the relevant account. Try this request against a record you can inspect.

<p align="center"><img src="docs/guide/figures/ai.svg" alt="Request, assistant and review in Tajrobe" width="624"></p>

> [!NOTE]
> Find mentors for a first team lead role. Show available times and explain what I need to confirm before booking. Leave the booking to me.

Choose **Find a mentor and book a session** in the workflow guide. The registered agent is `resana.talent_copilot`. This sequence uses registered tools. Verify the date, time zone, mentor and payment state on the session record. A held slot can expire. Reopen availability before starting a second payment.

<details>
<summary>Trace the agent’s tool calls</summary>

```mermaid
sequenceDiagram
    actor Person
    participant Run as Workflow
    participant P0 as Tajrobe
    Person->>Run: tajrobe_choose_mentor
    Note over Person,Run: Check account, permissions and inputs
    Run->>P0: find_mentors
    P0-->>Run: Result or request for review
    Run-->>Person: Inspect the record and any outstanding decision
```

</details>

> [!IMPORTANT]
> Check the active account and workspace before confirming a proposal. If a tool stops at a permission or approval step, inspect the saved record before retrying.

[![The Tajrobe AI guide and example request](docs/images/assistant-guide.png)](docs/guide/en/agents.md)

> [!CAUTION]
> A portfolio example can reveal a client’s private information. Remove identities and confidential project details before sharing material with a mentor.

**[Draft a 60-minute portfolio review and its preparation questions.](docs/guide/en/features.md#topic-become-mentor)**

![Draft a 60-minute portfolio review and its preparation questions.](docs/images/context.png)

## System design

Tajrobe keeps availability, bookings and session status. Confirm the time and payment state before joining. A proposed time on its own does not reserve a seat. Bring a Masir skill gap to the session. Write the agreed practice task in your plan and decide which results you want to show in Vitrin.

[![Tajrobe system architecture, components and data flow](docs/images/system-design.png)](docs/images/system-design.svg)

Open the [architecture explorer](docs/architecture/explore.html) in your checkout. Select a service to follow the request, trace a Copilot review or change replica counts to see how Kubernetes resource requests change.

[Open the vector diagram](docs/images/system-design.svg) · [Diagram source](docs/architecture/system.py) · [Components and data paths](docs/architecture/system.json) · [Rendering instructions](docs/architecture/render.md)

<details>
<summary>Trace an individual request</summary>

```mermaid
flowchart LR
  U["Mentee"] --> W["Mentor and question"]
  W --> P["Tajrobe API"]
  P --> C["Session availability"]
  C --> S[("A session plan")]
  U -. "Connected workflow" .-> A["Resana Copilot"]
  A --> G["Core identity and tool policy"]
  G --> P
  A -. "Optional inference" .-> M["Model router"]
  S --> V["Sessions"]
```

</details>

**88 documented HTTP operations** · **67 MCP tools** · **6 guided workflows** · **10 feature guides**

Use the [interface inventory](docs/guide/en/interfaces.md) to identify the operation and its product. The [interactive reference](apps/web/public/reference/index.html) includes the exported request and response definitions. A registered tool still needs the relevant user's access and an enabled product.

## Install with Docker

<p>
<a href="docs/guide/en/deployment.md#deploy-docker"><img src="docs/guide/badges/docker.svg" alt="Docker Compose" height="28"></a>
</p>

Run these commands in a checkout of this repository with Docker, Compose v2 and Make available. Run Core first and prepare the environment template. Register the callback, check the issuer, and assign different private values to the web session and calendar-feed settings. Use a private mentor and learner account for the first session.

```bash
set -eu
test -f .env || cp .env.example .env
docker compose up --build
```

Open [the development site](http://localhost:3360). Reserve the published host ports `3360`, `9360` when running the complete development stack. Use the same Compose project when reading the logs.

```bash
docker compose ps
docker compose logs --tail=60 web api worker
```

[Deployment guide](docs/guide/en/deployment.md) · [First workflow](docs/guide/en/features.md) · [Developer setup](DEVELOPMENT.md)

## Kubernetes and Helm

<p>
<a href="docs/guide/en/deployment.md#deploy-kubernetes"><img src="docs/guide/badges/helm.svg" alt="Helm" height="28"></a>
</p>

<p align="center"><img src="docs/guide/figures/kubernetes.svg" alt="Tajrobe Helm chart and 3 workloads" width="624"></p>

The [tajrobe chart](deploy/helm/tajrobe/Chart.yaml) describes 3 application components. Inspect its [values](deploy/helm/tajrobe/values.yaml) and render a preview before selecting an environment.

```bash
set -eu
umask 077
chart=deploy/helm/tajrobe
helm dependency build "$chart" --skip-refresh
helm lint "$chart"
preview=$(mktemp)
helm template tajrobe "$chart" --namespace resana > "$preview"
grep '^kind:' "$preview" | sort | uniq -c
printf 'Review %s locally\n' "$preview"
```

| Chart key | Enabled | Replicas | CPU request | Memory request | Autoscaling |
| --- | --- | --- | --- | --- | --- |
| `api` | Yes | 2 | 250m | 256Mi | HPA 2–10 |
| `web` | Yes | 2 | 200m | 256Mi | HPA 2–8 |
| `worker` | Yes | 1 | 450m | 384Mi | Off |

At the chart minimum, 5 application pods request 1.35 CPU cores and 1,408 MiB of RAM. [Compare replica counts](docs/explore.html?lang=en#kubernetes) in the downloaded guide and export the estimate as JSON. The `worker` pod includes the combined requests for `consumer`, `relay`, `worker`.

The table shows requests per replica and the chart’s autoscaling range. A dash means the value is unspecified. KEDA workloads require its operator and event sources.

> [!WARNING]
> Allow capacity for data services, system pods and overlapping replicas during a rollout. Keep cluster credentials and production values out of the checkout.

Verify slot availability on both sides of a booking. Compare the confirmed session time with the calendar feed before retrying an invitation. Inspect worker progress separately from the booking API.

## Ansible release checks

<p>
<a href="docs/guide/en/deployment.md#deploy-ansible"><img src="docs/guide/badges/ansible.svg" alt="Ansible" height="28"></a>
</p>

Use [the release playbook](deploy/ansible/release.yml) from the product checkout. The initial check leaves the cluster unchanged. Prepare an absolute, private values file for your target environment.

```bash
python3.13 -m venv .release-venv
. .release-venv/bin/activate
python -m pip install ansible==13.8.0
ansible-galaxy collection list kubernetes.core
helm version --short
ansible-playbook -i localhost, deploy/ansible/release.yml --check
```

[Review values, rollout and recovery](docs/guide/en/deployment.md) before enabling an install. Choose a single owner for a release. Check the existing state before switching tools.

## OpenTofu, Terraform and GitOps

<p>
<a href="docs/guide/en/deployment.md#deploy-infrastructure"><img src="docs/guide/badges/tofu.svg" alt="OpenTofu" height="28"></a>
<a href="deploy/cloud/preview/main.tf"><img src="docs/guide/badges/terraform.svg" alt="Terraform" height="28"></a>
<a href="docs/guide/en/deployment.md#deploy-vagrant"><img src="docs/guide/badges/vagrant.svg" alt="Vagrant" height="28"></a>
<a href="docs/guide/en/deployment.md#deploy-flux"><img src="docs/guide/badges/flux.svg" alt="Flux GitOps" height="28"></a>
</p>

<p align="center"><img src="docs/guide/figures/infrastructure.svg" alt="OpenTofu, Helm and Terraform" width="624"></p>

Compare a local render of the tajrobe chart with the Helm provider. Install Python 3.10+, Helm 3 and one of the two supported engines. Pick one command and set the preview Kubernetes version to match your target.

```bash
python3 deploy/cloud/run.py preview tofu --kube-version 1.35.0
python3 deploy/cloud/run.py preview terraform --kube-version 1.35.0
```

The sample chart renders **22 Kubernetes objects** without test hooks. Open the [OpenTofu guide](docs/explore.html?lang=en&engine=tofu#infrastructure) or [Terraform guide](docs/explore.html?lang=en&engine=terraform#infrastructure) in the checkout to compare the JSON counts, then review the plan with the release owner.

| Path | What it does |
| --- | --- |
| [OpenTofu and Terraform](deploy/cloud/preview/main.tf) | Compare resources by kind with a provider plan. The preview has no writable release. |
| [Remote state](deploy/cloud/release/main.tf) | Prepare a separate stage, review the Kubernetes namespace and lock state before applying a plan. |
| [Vagrant lab](deploy/cloud/Vagrantfile) | Package the chart at HEAD. Compare both engines in an isolated Ubuntu or Debian guest. |
| [Flux GitOps](deploy/cloud/run.py) | Generate a suspended HelmRelease for a reviewed Git source and a namespace-scoped values Secret. |

### Verify a release from GitHub and GHCR

<p>
<a href="docs/releases.md"><img src="docs/guide/badges/ghcr.svg" alt="GHCR" height="28"></a>
<a href=".github/workflows/release.yml"><img src="docs/guide/badges/signatures.svg" alt="Signatures" height="28"></a>
</p>

[Download the release package](https://github.com/resana-ai/tajrobe/releases) · [Browse GitHub Packages](https://github.com/orgs/resana-ai/packages)

Before rolling out Tajrobe, match the signed container images to the Helm chart and Git commit. The [release guide](docs/releases.md) lists the image paths, checksums and verification commands.

[Follow the release, VM and GitOps instructions](docs/guide/en/deployment.md) · [Explore the interactive guide](docs/explore.html#infrastructure)

## Explore the guides

[![Tajrobe interactive manual in dark mode](docs/images/manual-dark.png)](docs/explore.html)

Open `docs/explore.html` from the checkout in your browser. Select a numbered part of the illustration, search for a feature with **Ctrl+K** and follow its links to the relevant API and agent tools. The Markdown editions work directly in the repository.

[English guides](docs/guide/en/index.md) · [Workflow steps](docs/guide/en/agents.md) · [API inventory](docs/guide/en/interfaces.md)

[Docker Compose](docs/guide/en/deployment.md#deploy-docker) · [Helm](docs/guide/en/deployment.md#deploy-kubernetes) · [Ansible](docs/guide/en/deployment.md#deploy-ansible) · [OpenTofu and Terraform](docs/guide/en/deployment.md#deploy-infrastructure) · [Vagrant](docs/guide/en/deployment.md#deploy-vagrant) · [Flux](docs/guide/en/deployment.md#deploy-flux)
