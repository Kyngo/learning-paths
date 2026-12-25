---
title: "Risk Treatment & Statement of Applicability"
weight: 4
---

# Risk Treatment & Statement of Applicability

Risk treatment turns an assessment into a decision with an owner and a way to verify the result. The Statement of Applicability (SoA) records the controls the organization needs, why it needs them, and whether they are implemented.

## Choose a Treatment

| Option | Example |
|--------|---------|
| Avoid | Retire an obsolete export feature and remove its associated data flows. |
| Modify | Enforce workforce offboarding through identity automation and check for accounts outside it. |
| Share | Transfer some financial consequences under an insurance policy and review what remains with Harbor Desk. |
| Retain | Accept a low-impact risk within the organization’s criteria, with a named owner and review date. |

For each selected treatment, name the actions and controls, owners, deadlines, resources, verification evidence, and expected residual risk. Obtain the risk owner’s approval of the treatment plan and acceptance of the residual risk. When the expected reduction depends on controls still being implemented, track current exposure and validate the residual rating after the controls are operating.

| Risk | Treatment and owner | How to verify | Expected residual risk |
|------|---------------------|---------------|------------------------|
| R-01 | Platform Engineering integrates production access with centralized offboarding and reconciles identities outside the integration. | Compare HR’s departure list with identity-provider and cloud removal records. Confirm removal within 24 hours across both paths. | Likelihood 1 × impact 3 = 3, pending evidence and risk-owner decision. |
| R-02 | Platform Engineering adds quarterly restore exercises with a documented procedure and recovery measurements. | Restore isolated copies of ticket data, measure elapsed time and data loss, and verify integrity. | Likelihood 1 × impact 3 = 3, pending evidence and risk-owner decision. |
| R-03 | Support Engineering sends exports through an authenticated customer portal and adds a second-person review for manual exceptions. | Review the recipient verification records and sample manual exceptions. | Likelihood 1 × impact 3 = 3, pending evidence and risk-owner decision. |

## Compare Necessary Controls with Annex A

Annex A of ISO/IEC 27001:2022 contains 93 reference controls across four themes. There are 37 organizational, 8 people, 14 physical, and 34 technological controls.

Determine the controls your treatment needs, then compare them with Annex A to verify that you have considered the necessary controls. Document which Annex A controls are excluded and why. Include any necessary controls from other sources, such as a customer contract or your own service design. ISO/IEC 27002 gives implementation guidance for the reference controls.

## Build the SoA

The SoA includes the necessary controls, the reasons for their inclusion, their implementation status, and the reasons for excluding any Annex A controls. Owners and evidence references make it easier to maintain during operation and audit.

| Control | Decision and rationale | Implementation status | Owner and evidence |
|---------|------------------------|-----------------------|--------------------|
| A.5.18 Access rights | Included to manage production entitlements across personnel changes and departures (R-01). | Partial. Centralized accounts are covered. Reconciliation of local cloud accounts is pending. | Platform Engineering. Offboarding tickets and identity exports. |
| A.8.13 Information backup | Included to recover ticket data and meet recovery objectives (R-02). | Partial. Backup jobs run. A routine restore and verification process is being established. | Platform Engineering. Backup reports and restore exercise records. |
| A.7.6 Working in secure areas | Excluded. Harbor Desk staff work remotely and perform no work in designated secure areas. Responsibility for provider facilities is addressed through supplier controls. | Excluded from the implementation plan. | ISMS lead. Scope and cloud shared-responsibility assessment. |
| HD-01 Customer export verification | Included as a service-specific control for customer ticket exports (R-03). | Planned. Portal workflow and exception review are scheduled. | Support Engineering. Release record and sampled exception approvals. |

These are sample rows. Build the actual SoA against the complete Annex A reference set and include other controls needed by the organization. Revisit decisions when the scope, risks, obligations, or control implementation change.

## Practice

Choose a treatment for the integrity scenario from the previous section. Write a treatment plan entry with an owner, deadline, and verification method. Add a corresponding SoA row and explain how you would verify its implementation status. Identify which decision requires the risk owner’s sign-off.
