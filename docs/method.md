# Reconciliation Method

## Source data modeled
- Enterprise application inventory
- Application owners and contacts
- User and group assignments
- Last sign-in activity
- SAML signing certificate expiry
- Provisioning method and application criticality

## Analyst workflow
1. Confirm the inventory is complete.
2. Normalize application names and owner teams.
3. Flag missing accountability before technical findings.
4. Separate orphaned integrations from low-use but required applications.
5. Prioritize certificate expiry and critical manual provisioning.
6. Convert direct assignments to governed groups.
7. Record severity, evidence, recommended action, owner team, and status for every finding.
8. Re-run reconciliation after remediation and compare counts.
