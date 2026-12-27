# Tajrobe · AI agents

[Introduction](index.md) · [Features](features.md) · **AI agents** · [Interfaces](interfaces.md) · [Deployment](deployment.md) · [فارسی](../fa/agents.md)

Find a mentor who has led a transition into your target role. Compare available slots in your time zone, review the session conditions and prepare one example to discuss.

<p align="center"><img src="../figures/ai.svg" alt="Request, assistant and review" width="496"></p>

## Try this request

> Find mentors for a first team lead role. Show available times and explain what I need to confirm before booking. Leave the booking to me.

Open Copilot and check the active account, product and workspace. Choose a record you can inspect yourself. If several records match, identify the intended one before continuing.

![Tajrobe](../../images/assistant-guide.png)

## Find a mentor and book a session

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

The diagram follows the published workflow definition. A free-form model request can choose a different route. Read the inputs and tool order below before starting.

Verify the date, time zone, mentor and payment state on the session record. A held slot can expire. Reopen availability before starting a second payment.

Offer one concrete example and one decision for the session. Confirm the mentor’s availability and cancellation window before booking. Keep confidential employer or candidate records out of the shared notes.

## Registered workflows

### Review my plan and find a mentor

`career_plan` · `resana.talent_copilot` · Tool sequence

**Inputs** `job`

1. `masir.get_next_steps`
2. `tajrobe.find_mentors`

### Find a mentor and book a session

`tajrobe_choose_mentor` · `resana.talent_copilot` · Tool sequence

**Inputs** `topic`

1. `tajrobe.find_mentors`

### Choose an open time

`tajrobe_open_times` · `resana.talent_copilot` · Tool sequence

**Inputs** `from_run`, `offering_id`

1. `tajrobe.get_mentor_slots`

### Review a mentor session

`tajrobe_request_session` · `resana.talent_copilot` · Tool sequence

**Inputs** `from_run`, `offering_id`, `start`, `goal`

1. `tajrobe.book_session`

### Find a mentor session by code

`tajrobe_find_session` · `resana.talent_copilot` · Tool sequence

**Inputs** `code`

1. `tajrobe.search_records`

### Check my mentor sessions

`tajrobe_sessions` · `resana.talent_copilot` · Tool sequence

**Inputs** —

1. `tajrobe.list_my_sessions`

## Access and effects

<p align="center"><img src="../figures/access.svg" alt="Consent, scopes and restrictions" width="496"></p>

The list below describes registered tools. Product installation, consent, delegated scopes and the current role determine what a particular assistant can use. Direct product access and assistant access are checked separately.

`critical` × 8 · `outward` × 27 · `read` × 28 · `write` × 4

For a proposed change, compare the destination, contents, subject and effect with the source. Decline a stale proposal. After approval, open the resulting record in the product. For external actions, check the separate delivery or acceptance receipt.

[Interface and permission inventory](interfaces.md)

## Connect a model in Core

Configure inference on the Core service. Supply the credential through the server's secret manager. Keep it out of the browser, repository, image and logs. Free routes depend on provider capacity and the models currently in its catalogue.

```dotenv
CORE_AI_FREE_MODELS_ONLY=true
CORE_AI_OPENROUTER_DATA_COLLECTION=deny
CORE_AI_TRACE_CONTENT=false
```

For OpenRouter, provide `CORE_AI_OPENROUTER_API_KEY` on the server. Use a synthetic record and inspect the selected route, usage, cost, result and run identifier. A guided workflow may complete entirely through tools. Look for the actual inference receipt to confirm a model call.

## When a run stops

| Symptom | Next check |
| --- | --- |
| Tool unavailable | Check installation, account, scope and consent in that order. |
| Waiting for a decision | Inspect the revision, the eligible reviewer and required votes. |
| Incomplete model response | Keep the original draft. Inspect the finish reason and route capacity. |
| Unknown outcome after retry | Read the run history and target record before submitting another change. |

Verify slot availability on both sides of a booking. Compare the confirmed session time with the calendar feed before retrying an invitation. Inspect worker progress separately from the booking API.

[Introduction](index.md) · [Features](features.md) · **AI agents** · [Interfaces](interfaces.md) · [Deployment](deployment.md)
