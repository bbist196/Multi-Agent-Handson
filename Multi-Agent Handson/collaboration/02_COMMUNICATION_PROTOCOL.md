# Communication Protocol

All inter-agent messages MUST follow the format below and be saved as `.md` files in the `collaboration/messages/` directory.

---

## Message Format

```markdown
---
message_id: MSG-{YYYYMMDD}-{SEQ}
from: {Agent ID}
to: {Agent ID}
type: {Message Type}
priority: {HIGH | MEDIUM | LOW}
status: {PENDING | ACKNOWLEDGED | COMPLETED | REJECTED}
timestamp: {YYYY-MM-DD HH:MM}
references: {list of related message IDs or document names}
---

## Subject
{One-line description}

## Body
{Detailed content}

## Expected Response
{What the sender expects back}

## Deadline
{When a response is needed, if applicable}
```

---

## Message Types

| Type | Description | Used By |
|---|---|---|
| `PLAN_REVIEW_REQUEST` | Submit a plan for review | Decision_Lead -> Decision_Reviewer |
| `PLAN_REVIEW_FEEDBACK` | Feedback on a submitted plan | Decision_Reviewer -> Decision_Lead |
| `TASK_ASSIGNMENT` | Assign implementation work | Decision_Lead -> Code_Implementor |
| `TASK_COMPLETION` | Report that a task is done | Code_Implementor -> Decision_Lead |
| `CODE_REVIEW_REQUEST` | Submit code for review | Decision_Lead -> Code_Reviewer |
| `CODE_REVIEW_FEEDBACK` | Feedback on submitted code | Code_Reviewer -> Decision_Lead |
| `ESCALATION` | Flag a blocker or decision needed | Any agent -> Decision_Lead |
| `DECISION_RECORD` | Log a locked decision | Decision_Lead -> All |
| `STATUS_UPDATE` | Progress report | Decision_Lead -> Human |

---

## Message Naming Convention

Files are saved as:
```
collaboration/messages/MSG-{YYYYMMDD}-{SEQ}_{FROM}_{TO}_{TYPE_SHORT}.md
```

Example:
```
collaboration/messages/MSG-20260325-001_DecisionLead_DecisionReviewer_PlanReview.md
```

---

## Response Expectations

| Message Type | Expected Response Time | Required Action |
|---|---|---|
| `PLAN_REVIEW_REQUEST` | Before plan lock | Provide structured feedback |
| `TASK_ASSIGNMENT` | Acknowledge within session | Implement and report completion |
| `CODE_REVIEW_REQUEST` | Before code merge | Provide structured feedback |
| `ESCALATION` | Immediate | Decision_Lead must address |

---

## Review Feedback Format

For both Decision_Reviewer and Code_Reviewer, feedback must be structured as:

```markdown
## Review Summary
- **Status**: APPROVED / REVISION_REQUIRED / BLOCKED
- **Issues Found**: {count}

## Issues

### Issue 1
- **Severity**: BLOCKER / WARNING / SUGGESTION (for plans) or BUG / WARNING / STYLE (for code)
- **Location**: {section or file:line}
- **Description**: {what is wrong}
- **Recommendation**: {how to fix}

### Issue 2
...

## Overall Assessment
{Free-form summary}
```

---

## Escalation Protocol

1. If Code_Implementor encounters ambiguity in a task -> ESCALATION to Decision_Lead
2. If Code_Reviewer finds a BLOCKER -> Decision_Lead must resolve before proceeding
3. If Decision_Reviewer rejects a plan -> Decision_Lead revises and resubmits
4. If conflict between reviewers -> Human makes final call
