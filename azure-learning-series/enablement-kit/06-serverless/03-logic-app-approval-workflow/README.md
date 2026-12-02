# Scenario 3: The "No-Code" Approval Workflow (Azure)

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Serverless](../README.md) › **Scenario 3**

🛠️ **Hands-on runbook (step by step):** [Runbook-Serverless-POC3-Logic-App-Approval.pdf](Runbook-Serverless-POC3-Logic-App-Approval.pdf)

**Topic:** [Serverless](../README.md) · **Cloud:** Multi-cloud

## Real-world problem
The HR team needs a simple process: When a new employee starts, send an email to IT to create an account, then send a welcome email to the employee.

## Use case
Azure Logic Apps.

## Free-tier implementation (from the kit)
1. Create a Logic App.
2. **Task:** Use the designer to build a flow: "When a new email arrives (Outlook connector) -> Send an approval request -> If approved, add a row to an Excel spreadsheet."

## Verification checklist
- [ ] Trigger fires on new email
- [ ] Approval email received
- [ ] Approved → row added in Excel

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
