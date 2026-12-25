---
title: "Corrective Action & Continual Improvement"
weight: 7
---

# Corrective Action & Continual Improvement

A nonconformity occurs when a requirement has not been met. It can emerge from an internal or external audit, a control review, an incident investigation, or routine monitoring. Clause 10 addresses how an organization responds, investigates causes, checks whether actions were effective, and keeps improving the ISMS.

## Go from a Finding to a Verified Fix

| Step | Harbor Desk offboarding example |
|------|----------------------------------|
| Correct the immediate issue and manage consequences. | Revoke the local account if it is still active, review its activity during the gap, and use the incident procedure to assess any notification obligations. |
| Investigate the cause. | The identity integration handles centrally managed accounts. The offboarding process used that integration’s success signal as evidence for all accounts. Local cloud accounts were missing from the reconciliation. |
| Check for similar issues. | Review other contractor departures that had access to production, including accounts created outside the main identity system. |
| Implement corrective action. | Inventory local accounts, assign an owner to each, and add reconciliation against HR departures to the offboarding workflow. |
| Verify effectiveness. | Have a qualified reviewer check all eligible departures over the first month of operation, including at least one with a local account. Exercise that path with a controlled test if there are no eligible cases, then check a live case when one occurs. |
| Update the ISMS. | Revise the offboarding procedure and evidence index, reassess R-01, and update the status of A.5.18 in the SoA after verification. |

Keep the requirement, finding, consequences, actions, owner, dates, and results in a corrective action record. Define closure criteria before implementing the fix. In this example, closure requires evidence that the revised workflow finds and revokes local accounts within the existing deadline, with a reviewer documenting the result.

## Improve Beyond Individual Findings

Use audit results, control performance, incidents, near misses, and feedback to identify recurring weak points. For example, two restore exercises may meet their recovery objectives while consuming progressively more time. The Platform Lead could assign a follow-up to explain the trend, budget time to improve the restore procedure, and measure elapsed time at the next exercise.

Plan changes to the ISMS so responsibilities and evidence stay clear while the change is underway. When introducing a new identity provider, decide who owns offboarding during the transition, how both account populations will be checked, and when the organization will review the risk assessment, procedure, and SoA.

## Practice

Suppose Harbor Desk’s next recovery exercise takes six hours because the only usable copy of the restore instructions is stored inside the unavailable service. Write an immediate correction, a corrective action that addresses the cause, and an effectiveness test. Name the person who will review the evidence and decide whether the action can close.
