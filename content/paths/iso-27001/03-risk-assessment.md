---
title: "Information Security Risk Assessment"
weight: 3
---

# Information Security Risk Assessment

A useful risk assessment describes an event and its business consequences clearly enough for a risk owner to decide what to do. ISO/IEC 27001 calls for a repeatable assessment process with criteria for accepting and assessing risks. Use it at planned intervals and when significant changes are proposed or occur.

## Define the Criteria Before Scoring

Harbor Desk uses a qualitative scale for scenarios that could affect its service over the next 12 months. Assess likelihood in light of current controls. Use the highest relevant impact across confidentiality, integrity, and availability, taking customer commitments and other obligations into account.

| Score | Likelihood | Business impact |
|-------|------------|-----------------|
| 1 | Unlikely under current conditions | A limited issue recoverable within normal operations, with no material customer impact. |
| 2 | Plausible within the assessment period | Material disruption to some customers or meaningful remediation work. |
| 3 | Expected or recurring under current conditions | Significant exposure of customer data, loss of data integrity, or a major breach of a recovery commitment. |

Multiply the two scores to compare scenarios. Harbor Desk uses 1–2 for low risk, 3–4 for moderate risk, and 6–9 for high risk. The products of this scale are 1, 2, 3, 4, 6, and 9. Low risks may be accepted by the risk owner, moderate risks require a documented review and decision, and high risks must be escalated for treatment. Legal and contractual obligations still apply at every score.

Record the rationale alongside the score. A lack of recent incidents can reflect effective controls or poor visibility. Capture uncertainty, state any assumptions, and assign follow-up to gather missing evidence.

## Write and Evaluate Risk Scenarios

Use the pattern **condition or event → consequence to information → business impact**. “Backups” names a topic. “A restore fails after a storage outage, leaving support teams without ticket history beyond the customer recovery commitment” gives the team something it can evaluate.

| ID | Scenario and effect | Current controls and likelihood rationale | Impact rationale | Score | Risk owner |
|----|---------------------|-------------------------------------------|------------------|-------|------------|
| R-01 | A departed contractor retains production access, allowing unauthorized viewing of tickets. | HR sends a departure notification, but production account removal is tracked manually. A delay occurred during the previous quarter, making recurrence plausible. | Production access can expose customer information. | 2 × 3 = 6 | Head of Engineering |
| R-02 | A restore fails after a storage outage, making ticket history unavailable past the recovery target. | Automated hourly backups run, but the team has limited evidence of full restores. A restore failure is plausible. | A prolonged outage would breach a customer recovery commitment. | 2 × 3 = 6 | Platform Lead |
| R-03 | A support agent sends a ticket export to the wrong customer. | Exports are generated on request and the agent verifies the recipient manually. A recent near miss makes recurrence plausible. | An export could disclose sensitive customer information. | 2 × 3 = 6 | Support Lead |

Assess the in-scope service as it operates today. Keep proposed controls and their estimated effect in the treatment plan. A risk owner needs authority over the outcome or a path to someone who can make the decision. The person implementing a control can be a different owner.

## Keep the Register Current

Add the assessment date, scope, decision status, and next review date to each entry. Record what prompted a reassessment, such as a new cloud region, supplier change, significant incident, or revised customer requirement. Keep prior decisions available so a reviewer can trace what changed and why.

## Practice

Add an integrity scenario for Harbor Desk. State what could happen to ticket history, which current control affects its likelihood, and the business impact. Score it using the table. Give the same scenario to a second reviewer, compare the rationales, and record any clarification the scoring criteria need.
