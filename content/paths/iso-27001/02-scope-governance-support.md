---
title: "Scope, Governance & Support"
weight: 2
---

# Scope, Governance & Support

The ISMS scope says which parts of the organization, services, locations, and activities the management system covers. Its boundaries determine what risks to assess, who needs to be involved, and what any resulting certificate describes.

## Understand the Context

Start with the business outcome the ISMS supports. At Harbor Desk, customers need their ticket data to remain confidential and accessible to their teams. A context review can use a short table to connect internal and external issues to ISMS decisions.

| Issue | What it means for the ISMS |
|-------|-----------------------------|
| One platform team operates production and its backups. | Assign recovery responsibilities and ensure someone can cover the primary operator. |
| The production environment depends on a cloud provider and an identity provider. | Record which responsibilities Harbor Desk retains and which the providers perform. |
| A customer contract sets incident notification timelines. | Document the clock start, recipients, and decision owner in the response procedure. |
| Regional disruptions could affect cloud regions or remote operators. | Assess the relevance of climate change to recovery planning and document the determination. |

ISO/IEC 27001:2022 Amendment 1:2024 requires the organization to determine whether climate change is a relevant issue for the ISMS. The amendment also notes that relevant interested parties can have climate-related requirements. Examples to consider include supplier continuity commitments and customer requirements for recovery under regional disruptions.

Interested parties may include customers, employees, regulators, and suppliers. For each relevant party, record its relevant requirements, the source of each requirement, and which requirements the ISMS will address. For example, a contractually agreed retention period goes into the obligations register with an owner and a link to the data retention process.

## Draw the Boundary

List the product or service, supporting activities, people and locations involved, information flows, and external dependencies. Check the boundary with the people who operate the service. Document the scope and revisit it when the business changes.

> **Example scope.** The ISMS covers the design, development, deployment, operation, and support of the Harbor Desk customer support platform. It includes the remote engineering and support teams, production cloud accounts, and supporting identity, source control, and deployment services. Corporate payroll processing is outside the scope. The interface with HR that triggers removal of workforce access remains in scope.

A cloud service can be outside the organization’s direct control while still being an important dependency of an in-scope service. Document the interface, the division of responsibilities, and how the supplier’s obligations are monitored.

## Assign Ownership

| Role | Example responsibility |
|------|------------------------|
| Top management | Sets direction, approves the security policy, provides resources, and reviews ISMS performance. |
| ISMS lead | Coordinates the programme, maintains reporting, and escalates overdue work. |
| Risk owner | Approves the treatment plan and accepts residual risk under the organization’s criteria. |
| Control owner | Operates a control and maintains evidence of how it performed. |
| Internal auditor | Evaluates selected requirements and processes with objectivity and impartiality. |

The information security policy gives the organization its direction and a basis for setting objectives. For each objective, plan the actions, resources, owner, completion date, and method of evaluation. Make time for security work and identify the competence each role needs. For instance, an on-call engineer can demonstrate restore competence in a supervised exercise, with the result kept as evidence. Establish who communicates about the ISMS, with whom, when, and how.

## Control Documented Information

Give each procedure or policy an owner, a version, and an approval state. Keep the approved version accessible to the people who use it. Define access, retention, and disposal for sensitive evidence, and preserve the version that applied when a decision or action occurred. Track external documents that the ISMS depends on, such as a relevant contract or supplier operating guide.

## Practice

Write a scope statement for Harbor Desk. Draw a boundary around its in-scope teams, services, and information. Add one shared corporate process and two external suppliers, then explain which parts of each relationship the ISMS needs to manage. List three interested-party requirements and assign each an owner.
