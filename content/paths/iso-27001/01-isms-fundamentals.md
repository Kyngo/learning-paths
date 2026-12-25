---
title: "ISMS Fundamentals"
weight: 1
---

# ISMS Fundamentals

An information security management system (ISMS) brings together the people, rules, processes, and records an organization uses to manage information security. A backup job belongs to the technical system. The decision about which data to back up, who verifies recovery, and what happens when recovery fails belongs to the ISMS.

## What the ISMS Protects

Information can be stored in a database, printed on paper, held by a supplier, or discussed in a support call. The same three security properties apply across those forms.

| Property | Question | Example at Harbor Desk |
|----------|----------|------------------------|
| Confidentiality | Who can see or receive this information? | Only authorized people can view a customer’s support tickets. |
| Integrity | How do we keep information accurate and complete? | A ticket’s history shows who changed it and when. |
| Availability | Can authorized users access the service and information when they need it? | Support teams can recover tickets within agreed recovery targets after a disruption. |

Security objectives translate these properties into results the organization can evaluate. For example, Harbor Desk aims to demonstrate once per quarter that its ticket data can be restored within four hours and with at most one hour of data loss. It needs a named owner, a way to test both targets, and a process for reviewing failures.

## How ISO/IEC 27001 Is Organized

Clauses 4–10 contain the requirements for the ISMS. Annex A provides a reference set of information security controls for checking the controls chosen through risk treatment.

| Clause | Focus | Example output |
|--------|-------|----------------|
| 4 | Context | Scope statement and interested-party requirements |
| 5 | Leadership | Information security policy and assigned responsibilities |
| 6 | Planning | Risk criteria, treatment decisions, security objectives, and planned ISMS changes |
| 7 | Support | Resources, competence records, communications, and controlled documents |
| 8 | Operation | Risk assessment and treatment results, operational procedures, and control records |
| 9 | Performance evaluation | Measurements, internal audit results, and management review decisions |
| 10 | Improvement | Corrective action records and improvements to the ISMS |

ISO/IEC 27001 defines the requirements an organization can be audited against. ISO/IEC 27002 explains how to select, design, and operate controls. ISO/IEC 27005 provides additional guidance on managing information security risk.

## Follow One Decision Through the ISMS

1. Harbor Desk identifies that storage failure could make ticket data unavailable.
2. The service owner evaluates the likely business impact and selects recovery controls.
3. Platform Engineering runs and records a restore exercise.
4. The ISMS lead reviews whether the exercise met the recovery targets.
5. Management reviews any missed target, assigns resources, and follows up on the next exercise.

Each step produces information the next person can use. If the restore fails, the record directs attention to the operational gap and gives the team a way to check whether the fix worked.

## Practice

Choose a service you know. For each of confidentiality, integrity, and availability, name one relevant piece of information, describe what failure would look like, and identify one person or role who would need to act. Turn one of the three into an objective with a measurable target.
