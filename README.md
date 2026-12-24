# Identity Application Reconciliation Lab

## Objective
Reconcile a 40-application enterprise SSO inventory and identify ownership, testing, assignment, certificate, activity, provisioning, and legacy authentication risks.

## Important scope note
This lab uses synthetic retail-style application data. It does not contain real company data and it does not connect to a production Microsoft Entra ID tenant. The workflow models how an identity analyst would reconcile exports from enterprise applications, owners, assignments, and sign-in activity.

## Method
1. Inventory each application with protocol, owner, technical contact, test contact, provisioning method, assignment model, last sign-in activity, SAML certificate expiry, and criticality.
2. Run `scripts/reconcile_apps.py` against `data/enterprise_applications.csv`.
3. Review `output/findings.csv` and prioritize High findings first.
4. Assign each finding an owner, recommended action, and status.
5. Validate fixes with the application test contact before production change.

## Findings rules
- Missing or departed application owner
- Missing test contact
- Missing technical contact
- No sign-in activity in more than 90 days
- SAML certificate expiring within 60 days
- Direct user assignments instead of governed groups
- Active application with no assignments
- LDAP or API key legacy authentication pattern
- Manual provisioning for a critical application

## How to run
```bash
python3 scripts/reconcile_apps.py
```

## Results

- **Applications reviewed:** 40
- **Total findings:** 54
- **High findings:** 19
- **Medium findings:** 35

Top finding categories:

- No recent sign-in activity: 12
- Direct user assignments: 9
- Missing or departed application owner: 8
- Missing test contact: 8
- Legacy authentication pattern: 8

Examples of High findings requiring priority review:

- Point of Sale Reporting had a SAML certificate expiring in 8 days.
- Warehouse Management had no recent sign-in activity for 180 days.
- VPN Gateway used manual provisioning for a critical application.

## Screenshots

### Terminal summary
*Taken before the missing technical contact check was added, so it shows 52 findings instead of 54.*

![Terminal summary](screenshots/01-terminal-summary.png)

### Findings table
Part of `output/findings.csv`, viewed on GitHub.

![Findings table](screenshots/02-findings-spreadsheet.png)

## What this demonstrates
Identity inventory reconciliation, SSO application governance, ownership accountability, certificate lifecycle tracking, access assignment hygiene, and evidence-based remediation planning.

## Limitations
Synthetic data cannot prove production Entra ID administration. The next phase is to repeat the same reconciliation using exports from a personal lab tenant after configuring enterprise applications, owners, groups, and sign-in logs.
