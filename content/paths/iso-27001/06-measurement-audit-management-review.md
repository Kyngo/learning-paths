---
title: "Measurement, Internal Audit & Management Review"
weight: 6
---

# Measurement, Internal Audit & Management Review

Clause 9 asks the organization to evaluate the ISMS and its controls. Measurements show outcomes over time. Internal audits evaluate selected requirements and processes against criteria. Management reviews use these results to decide what needs attention, resources, or change.

## Define a Measure Someone Can Reproduce

For each measure, identify what is measured, the method and source, when data is collected and evaluated, and who performs those tasks. Agree on a target and what action a missed target will trigger.

| Measure | Sources and method | Target and action |
|---------|--------------------|-------------------|
| Production access removed on time | Each month, the access control owner reconciles HR departures that held production access with identity and cloud revocation timestamps. Calculate the share that had all production entitlements removed within 24 hours. | 100%. Investigate each overdue case and report unresolved access to the on-call lead. |
| Quarterly restoration meets recovery objectives | The Platform Lead reviews the latest exercise record for elapsed recovery time, data loss, and integrity checks. | RTO ≤ 4 hours, RPO ≤ 1 hour, and integrity checks pass. Assign fixes and retest after a miss. |

If 11 of 12 departures met the access deadline, report 11/12 (about 92%) alongside the exception. Show a period with no eligible departures as having no cases. Separately report evidence gaps until the owner can reconcile them.

## Run an Internal Audit

Manage a planned audit programme that considers process importance and previous audit results. Choose each audit’s criteria and scope, and select auditors who can act objectively and impartially. At a small company, a qualified employee from another team or an independent external auditor may be able to evaluate work they did not perform.

An auditor reviewing Harbor Desk’s offboarding could do the following:

1. Use the approved offboarding procedure and its 24-hour criterion.
2. Obtain the population of departures from HR and match it to historical production entitlements. Sampling from closed offboarding tickets alone would miss departures that never got a ticket.
3. Select a targeted sample that includes employee and contractor departures, with central and local production accounts where relevant. Record the population, period, and selection method.
4. Compare the effective departure time with the final revocation timestamp. Review documented exceptions against the procedure.
5. Report results to relevant management and retain audit evidence according to its sensitivity.

> **Example nonconformity.** The procedure requires removal of all production access within 24 hours of departure. One of five sampled contractor departures retained a local production account for 72 hours after departure. The HR departure record and cloud revocation log for case HD-047 establish the timestamps.

The finding identifies the criterion and the evidence. Extend testing when an exception suggests a wider issue, and keep the conclusion within the population and period examined.

## Review the ISMS with Top Management

At planned intervals, top management reviews prior actions, changes to internal and external context and interested-party needs, and relevant feedback. Bring trends in security performance, including objective results, measurements, audits, nonconformities and corrective actions. Review risk assessment results, treatment status, and opportunities to improve.

Record decisions about changes and improvement opportunities, with owners and follow-up dates. For the offboarding gap, management could fund a local-account inventory and daily reconciliation, assign a Platform Lead to deliver it, and schedule an effectiveness review after the first month of operation.

## Practice

Draft a one-page audit plan for offboarding or recovery at Harbor Desk. State the scope, criteria, evidence sources, sample approach, and auditor. Then write one management review decision that could follow from a missed recovery target.
