# Scenario 1: The "Instant" Image Resizer (AWS)

[Repository home](../../../README.md) › [Enablement kit](../../README.md) › [Serverless](../README.md) › **Scenario 1**

🛠️ **Hands-on runbook (step by step):** [Runbook-Serverless-POC1-Lambda-Image-Resizer.pdf](Runbook-Serverless-POC1-Lambda-Image-Resizer.pdf)

**Topic:** [Serverless](../README.md) · **Cloud:** Multi-cloud

## Real-world problem
Users upload 10MB photos to your app. Mobile users on slow data connections are complaining because the images are too large.

## Use case
AWS Lambda with S3 Trigger.

## Free-tier implementation (from the kit)
1. Create an S3 bucket named `uploads`.
2. Write a Lambda function (Python) that resizes images.
3. **Task:** Configure S3 to trigger the Lambda on "PUT" (Upload). Upload a large image. Watch the bucket automatically generate a thumbnail.

## Verification checklist
- [ ] Lambda has S3 read/write IAM permissions
- [ ] Thumbnails written to a different prefix/bucket (avoid recursive triggers!)
- [ ] Thumbnail appears after upload

## My implementation
<!-- Commands, IaC (Bicep/Terraform/CLI), manifests and scripts go in this folder. Describe the approach here. -->

## Screenshots / evidence
<!-- Put images in ./screenshots and link them here. -->

## Cleanup
<!-- Commands to delete everything this scenario created, so it costs nothing. -->

## Learnings & gotchas
-
