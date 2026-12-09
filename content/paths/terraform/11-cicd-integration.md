---
title: "CI/CD Integration"
weight: 11
---

## Why Automate Terraform?

Running Terraform manually introduces risk:

- Wrong environment targeted
- Unapproved changes applied
- No audit trail
- State corruption from concurrent runs
- Inconsistent workflows between team members

CI/CD pipelines enforce a consistent, safe, auditable workflow.

```mermaid
flowchart LR
    Dev["Developer"] -->|"Push code"| MR["Merge Request"]
    MR -->|"Auto"| Plan["terraform plan"]
    Plan -->|"Review"| Approve["Peer Approval"]
    Approve -->|"Merge"| Apply["terraform apply"]
    Apply -->|"Auto"| Notify["Notification"]
```

---

## The Standard Workflow

```mermaid
flowchart TD
    subgraph MR["On Merge Request"]
        Fmt["terraform fmt -check"]
        Fmt --> Validate["terraform validate"]
        Validate --> Plan["Optional speculative plan with trusted, restricted access"]
        Plan --> Comment["Review a sanitized preview"]
    end
    
    subgraph Merge["On Merge to Main"]
        Init["terraform init"]
        Init --> PlanProd["terraform plan -out=tfplan"]
        PlanProd --> ReviewProd["Review saved production plan"]
        ReviewProd --> ApplyProd["terraform apply tfplan"]
        ApplyProd --> Notify["Notify team"]
    end
    
    MR -->|"Approved + Merged"| Merge
```

### Key Principles

1. **Validate every MR** — use a speculative preview when the workflow can access the target safely
2. **Plan production after merge** — review the plan for the exact commit and deployment target
3. **Apply the reviewed plan** — bind the apply to the saved plan from the same trusted run
4. **Never auto-approve production** — require manual gate for prod

---

## GitLab CI Example

```yaml
# .gitlab-ci.yml
include:
  - project: dx/cloud/ci-cd/terraform/terraform-project-pipeline
    ref: v2.6.2
    file: terraform-pipeline.gitlab-ci.yml

variables:
  TERRAFORM_IMAGE_VERSION: "1.17.2"
  ENABLE_TEST_ENV: "true"
  ENABLE_PRE_ENV: "true"
  ENABLE_PROD_ENV: "true"
  AWS_DEPLOY_ACCOUNT_ALIAS: "TUIDS"

stages:
  - lint
  - plan
  - apply
```

The shared include above is specific to the organization that hosts it. For a standalone pipeline, start with the example below.

### Custom Pipeline (Without Shared Template)

Run credential-free validation in merge requests. Create saved plans for the test and production environments on the protected default branch. Configure short-lived credentials for the plan and apply jobs and require a production deployment approval in GitLab. Restrict plan logs and artifacts because they can contain sensitive data.

```yaml
stages:
  - validate
  - plan
  - apply

variables:
  TF_ROOT: "states/main"
  TF_IN_AUTOMATION: "true"

.terraform-base:
  image:
    name: hashicorp/terraform:1.17.2
    entrypoint: [""]
  before_script:
    - cd "$TF_ROOT"

.terraform-deployment:
  extends: .terraform-base
  before_script:
    - cd "$TF_ROOT"
    - terraform init -input=false -lockfile=readonly -backend-config="../../config/backend/${ENVIRONMENT}.tfbackend"
  rules:
    - if: '$CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH'

validate:
  extends: .terraform-base
  stage: validate
  script:
    - terraform fmt -check -recursive
    - terraform init -backend=false -input=false -lockfile=readonly
    - terraform validate
  rules:
    - if: '$CI_PIPELINE_SOURCE == "merge_request_event"'
    - if: '$CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH'

plan:test:
  extends: .terraform-deployment
  stage: plan
  variables:
    ENVIRONMENT: test
  script:
    - terraform plan -input=false -var-file=../../config/variables/test.tfvars -out=test.tfplan
  artifacts:
    paths: [states/main/test.tfplan]
    access: maintainer
    expire_in: 1 day

plan:prod:
  extends: .terraform-deployment
  stage: plan
  variables:
    ENVIRONMENT: prod
  script:
    - terraform plan -input=false -var-file=../../config/variables/prod.tfvars -out=prod.tfplan
  artifacts:
    paths: [states/main/prod.tfplan]
    access: maintainer
    expire_in: 1 day

apply:test:
  extends: .terraform-deployment
  stage: apply
  variables:
    ENVIRONMENT: test
  script:
    - terraform apply -input=false test.tfplan
  needs:
    - job: plan:test
      artifacts: true

apply:prod:
  extends: .terraform-deployment
  stage: apply
  variables:
    ENVIRONMENT: prod
  script:
    - terraform apply -input=false prod.tfplan
  needs:
    - job: plan:prod
      artifacts: true
  environment: production
  when: manual
  allow_failure: false
```

The validate job needs the committed provider lock file but has no dependency on a remote state backend. Each apply downloads only its own plan from the same pipeline. See [GitLab's artifact access](https://docs.gitlab.com/ci/yaml/#artifactsaccess) and [deployment approval](https://docs.gitlab.com/ci/environments/deployment_approvals/) guidance before enabling production applies.

---

## GitHub Actions Example

Pull requests run formatting and validation without production access. A trusted push to `main` creates the production plan. A reviewer inspects the plan job's restricted log and approves the `production` environment before the apply job retrieves the saved plan from that same run.

Prerequisites are a private repository with appropriately restricted Actions access, a committed provider lock file, and a protected `main` branch. Configure the `production` environment with required reviewers and restrict it to `main`. Set `TF_PLAN_ROLE_ARN` and `TF_APPLY_ROLE_ARN` as repository or environment variables. Set up [GitHub OIDC in AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws) with a planning role restricted to this repository's `main` branch and an apply role restricted to its `production` environment. Give the planning role read access to managed resources and access to the state lock. Grant write access to managed resources only to the apply role. Use HCP Terraform or a restricted artifact store for production plans when repository-wide Actions access is too broad.

```yaml
name: Terraform
on:
  pull_request:
    branches: [main]
  push:
    branches: [main]

permissions:
  contents: read

env:
  TF_VERSION: "1.17.2"
  TF_IN_AUTOMATION: "true"

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          persist-credentials: false
      - uses: hashicorp/setup-terraform@v4
        with:
          terraform_version: ${{ env.TF_VERSION }}
      - run: terraform fmt -check -recursive
      - run: terraform init -backend=false -input=false -lockfile=readonly
      - run: terraform validate

  plan:
    needs: validate
    outputs:
      artifact_id: ${{ steps.upload.outputs.artifact-id }}
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    permissions:
      contents: read
      id-token: write
    steps:
      - uses: actions/checkout@v7
        with:
          persist-credentials: false
      - uses: hashicorp/setup-terraform@v4
        with:
          terraform_version: ${{ env.TF_VERSION }}
      - uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: ${{ vars.TF_PLAN_ROLE_ARN }}
          aws-region: eu-central-1
      - run: terraform init -input=false -lockfile=readonly
      - run: terraform plan -input=false -no-color -out=tfplan
      - id: upload
        uses: actions/upload-artifact@v7
        with:
          name: tfplan-${{ github.run_id }}-${{ github.run_attempt }}
          path: tfplan
          if-no-files-found: error
          retention-days: 1

  apply:
    needs: plan
    runs-on: ubuntu-latest
    environment: production
    permissions:
      contents: read
      id-token: write
    steps:
      - uses: actions/checkout@v7
        with:
          persist-credentials: false
      - uses: hashicorp/setup-terraform@v4
        with:
          terraform_version: ${{ env.TF_VERSION }}
      - uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: ${{ vars.TF_APPLY_ROLE_ARN }}
          aws-region: eu-central-1
      - uses: actions/download-artifact@v8
        with:
          artifact-ids: ${{ needs.plan.outputs.artifact_id }}
      - run: terraform init -input=false -lockfile=readonly
      - run: terraform apply -input=false tfplan
```

If the plan expires or becomes stale because the target state changes, rerun the full workflow and review the new plan. The artifact ID ties apply to an immutable plan from this run. Pin third-party actions to reviewed commit SHAs in production.

---

## Plan Artifacts

The plan file captures the exact changes that were reviewed:

```bash
# Generate plan file
terraform plan -out=tfplan

# Apply the exact plan (not re-planning)
terraform apply tfplan
```

Why this matters:

- Between plan and apply, infrastructure could change
- Without a saved plan, `apply` re-plans and might do something different
- Applying the saved plan uses the reviewed operations. A stale plan must be regenerated and reviewed.
- Binary plan files can store [sensitive values in cleartext](https://developer.hashicorp.com/terraform/cli/commands/plan). Restrict access to plans and logs, avoid public uploads, and keep retention short.

---

## Security in CI/CD

### Credential Management

```mermaid
flowchart TD
    Pipeline["CI/CD Pipeline"]
    Pipeline --> OIDC["OIDC Federation<br>(preferred)"]
    Pipeline --> Secrets["CI/CD Secrets<br>(env variables)"]
    
    OIDC --> AWS["AWS STS<br>AssumeRoleWithWebIdentity"]
    Secrets --> AWS2["AWS STS<br>AssumeRole"]
```

**Best practice:** Use OIDC federation — no long-lived credentials:

```yaml
# GitLab CI with OIDC
assume-role:
  id_tokens:
    GITLAB_OIDC_TOKEN:
      aud: https://gitlab.com
  script:
    - >
      export $(aws sts assume-role-with-web-identity
      --role-arn $ROLE_ARN
      --web-identity-token $GITLAB_OIDC_TOKEN
      --role-session-name "gitlab-ci-${CI_PIPELINE_ID}"
      --query 'Credentials.[AccessKeyId,SecretAccessKey,SessionToken]'
      --output text | xargs -n3 printf 'AWS_ACCESS_KEY_ID=%s AWS_SECRET_ACCESS_KEY=%s AWS_SESSION_TOKEN=%s')
```

### Least Privilege

Grant infrastructure permissions separately according to the resources each role manages. The following example is limited to the state and native lock objects of a single default workspace. Add KMS permissions when the bucket uses a customer managed key. A planning role can omit state writes if it only runs ordinary speculative planning.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::terraform-state",
      "Condition": {
        "StringLike": {
          "s3:prefix": ["prod/terraform.tfstate", "prod/terraform.tfstate.tflock"]
        }
      }
    },
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject"],
      "Resource": "arn:aws:s3:::terraform-state/prod/terraform.tfstate"
    },
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"],
      "Resource": "arn:aws:s3:::terraform-state/prod/terraform.tfstate.tflock"
    }
  ]
}
```

---

## Automated Checks

### Pre-Plan Checks

| Tool | Purpose |
|------|---------|
| `terraform fmt -check` | Code formatting |
| `terraform validate` | Syntax and type validation |
| `tflint` | Linting (deprecated resources, naming) |
| `checkov` / `tfsec` | Security scanning |
| `infracost` | Cost estimation |

### Post-Plan Checks

| Check | Purpose |
|-------|---------|
| Plan has no errors | Basic sanity |
| No unexpected destroys | Safety gate |
| Cost delta within budget | Financial control |
| No security violations | Compliance |

---

## Environment Promotion

```mermaid
flowchart LR
    MR["Merge Request"] -->|"plan"| Review["Review Plan"]
    Review -->|"merge"| Test["Apply to Test"]
    Test -->|"auto"| Staging["Apply to Staging"]
    Staging -->|"manual gate"| Prod["Apply to Prod"]
```

```yaml
# Progressive deployment
apply:test:
  stage: deploy
  script: terraform apply -var-file=config/variables/test.tfvars -auto-approve
  rules:
    - if: $CI_COMMIT_BRANCH == "main"

apply:staging:
  stage: deploy
  script: terraform apply -var-file=config/variables/staging.tfvars -auto-approve
  needs: [apply:test]
  rules:
    - if: $CI_COMMIT_BRANCH == "main"

apply:prod:
  stage: deploy
  script: terraform apply -var-file=config/variables/prod.tfvars -auto-approve
  needs: [apply:staging]
  when: manual
  rules:
    - if: $CI_COMMIT_BRANCH == "main"
```

---

## Key Takeaways

1. **Never apply manually in production** — CI/CD enforces review, approval, and audit
2. **Plan on MR, apply on merge** — everyone sees changes before they happen
3. **Save plan artifacts** — ensures reviewed plan = applied plan
4. **Use OIDC over static credentials** — no long-lived secrets in CI/CD
5. **Gate production with manual approval** — human must click to deploy to prod
6. **Add security scanning** — tfsec/checkov catch misconfigurations before apply
7. **Progressive promotion** — test → staging → prod with gates between each
