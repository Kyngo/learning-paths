---
title: "Operating Controls & Collecting Evidence"
weight: 5
---

# Operating Controls & Collecting Evidence

Clause 8 puts risk decisions into operation. Define the criteria for how processes run, carry out the risk treatment plan, retain the assessment and treatment results, and control relevant externally provided processes, products, or services. When an unplanned change affects a control, review the consequences and take action as needed.

## Turn a Control into a Procedure

An offboarding procedure starts when HR records a departure. The control owner needs to know which systems are covered, what action is due, when to escalate, and which records demonstrate that the action occurred.

| Step | Responsibility | Record |
|------|----------------|--------|
| Record the effective departure time and affected identity. | HR | Departure case ID with an effective timestamp. |
| Open an offboarding case and revoke access within the applicable deadline. | Platform Engineering | Offboarding ticket and identity-provider event with timestamps. |
| Reconcile local accounts and shared entitlements that the primary identity provider cannot remove. | Platform Engineering | Cloud account reconciliation report and revocation events. |
| Escalate a missed deadline or access that remains active after the procedure runs. | On-call lead | Escalation or incident record with a named owner. |
| Review the departure population for missed cases. | Control owner | Review date, population count, exceptions, and follow-up. |

Harbor Desk uses a 24-hour limit for removing production access in this scenario. The actual deadline should come from the organization’s risk decisions and obligations. Measure completion from the effective departure time to confirmed removal of the final production entitlement.

## Test Recovery Against Its Objectives

Harbor Desk’s quarterly exercise restores a copy of ticket data in an isolated environment. The recovery time objective (RTO) is the target time to restore service. The recovery point objective (RPO) is the target maximum loss of recent data, expressed as time. Decide what counts as restored before the exercise starts.

| Objective | How Harbor Desk checks it | Example result |
|-----------|---------------------------|----------------|
| RTO of at most 4 hours | Measure from the simulated disruption to a validated, usable service. | 3 hours 20 minutes |
| RPO of at most 1 hour | Compare the simulated disruption time with the timestamp of the most recent committed data confirmed in the restored copy. | 45 minutes |
| Integrity of restored ticket data | Compare expected record counts and verify selected ticket histories and attachments. | All sampled records and attachments matched. |

Keep the test date, scope, operator, measured results, exceptions, and follow-up. Handle the restored data according to its classification and dispose of the exercise copy through the approved process.

## Manage Supplier Responsibilities

The cloud provider operates physical infrastructure. Harbor Desk configures data retention, manages tenant access, and tests its own recovery procedure. Document this split. Before onboarding and at planned reviews, check what the contract covers, the scope and date of any assurance reports, incident notification terms, and how the company can recover or remove its data when the relationship ends.

## Collect Evidence During the Work

Useful evidence shows what operated, who performed or reviewed it, when it happened, and whether it met the criteria. A policy shows what should happen. An approved policy plus a dated record of the control running helps a reviewer evaluate both its design and its operation.

Link evidence to the corresponding control and period in an evidence index. Record the source, accountable owner, and access restrictions. Store sensitive records in their approved systems and use authorized, redacted excerpts when appropriate. For a periodic review, retain the complete population or a reproducible way to obtain it so the reviewer can see what the evidence covers.

## Practice

Write an evidence index entry for each Harbor Desk recovery objective and each step of the offboarding procedure. Identify one record that could give a misleading impression of success if reviewed alone, then name the second source you would compare it with.
