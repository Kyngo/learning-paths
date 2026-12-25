---
title: "Capstone: Build a Small ISMS"
weight: 9
---

# Capstone: Build a Small ISMS

Harbor Desk runs a customer support platform with a remote workforce, a hosted identity provider, and cloud production infrastructure. Its customers expect restricted access to support tickets and reliable recovery. The company uses a 24-hour offboarding deadline for production access, a four-hour recovery time objective, and a one-hour recovery point objective.

Build a set of ISMS records for this scenario and run a mock internal audit. Use fictional names and records for the exercise.

## Build the Records

1. **Scope and governance.** Write a scope statement and a short information security policy. List interested parties, relevant requirements, named roles, and two measurable objectives. Explain how your scope addresses the HR offboarding interface and the cloud provider.
2. **Assessment.** Define likelihood, impact, and acceptance criteria. Record R-01 (offboarding), R-02 (restores), and one additional risk. Include the current controls, owner, reasoning for the score, and review date.
3. **Treatment.** Choose actions and owners for each risk. Add deadlines, evidence of completion, and expected residual risk. Record a risk-owner decision or specify what evidence the owner is waiting for.
4. **Statement of Applicability.** Draft rows for A.5.18 and A.8.13, for any additional necessary control you chose, and for one justified Annex A exclusion. For a full SoA, compare your necessary controls against all Annex A entries using a copy of the standard.
5. **Operation.** Write one offboarding procedure and one restore test procedure. For each, identify what the operator records and how they escalate a missed criterion.
6. **Evaluation.** Create an internal audit plan, record one finding from the sample below, and write a management review decision and corrective action.

## Audit the Offboarding Sample

The table lists the complete production-access departure population for the exercise. All timestamps use UTC. Compare the effective departure time to the last production access removal. An open case has no revocation record as of **10 May at 12:00 UTC**.

| Departure | Effective | Last production access removed | Source |
|-----------|-----------|--------------------------------|--------|
| HD-021 | 3 May at 09:00 | 3 May at 11:00 | Identity-provider event |
| HD-035 | 4 May at 09:00 | 5 May at 08:00 | Identity-provider event |
| HD-047 | 5 May at 10:00 | 8 May at 10:00 | Cloud account revocation event |
| HD-052 | 10 May at 09:00 | Open | HR departure record and account inventory |

Calculate how many cases met the deadline, how many missed it, and how many still have time left. Draft a finding that cites the timing criterion and the supporting record. Check your reasoning against the worked result below.

HD-021 and HD-035 were removed within 2 and 23 hours, respectively. HD-047 took 72 hours and missed the deadline. HD-052 has been open for 3 hours and is still within its allowed window. At the audit cutoff, two of the three cases with elapsed deadlines met the target. Track HD-052 separately until completion or expiry of its deadline.

## Check Your Evidence Trail

- Start with R-01 and find its treatment decision, SoA entry, operating procedure, and audit evidence.
- Start with the HD-047 finding and trace it to the record, corrective action, and proposed effectiveness check.
- Check that the scope, control owners, dates, and implementation status agree across documents.
- Ask a colleague to follow the same links and explain the current risk decision using the records alone.

The capstone is complete when a reviewer can trace each selected risk to an accountable owner, an operational decision, and evidence the organization uses to evaluate the result.
