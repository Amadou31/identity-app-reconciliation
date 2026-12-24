#!/usr/bin/env python3
"""Reconcile a synthetic enterprise application inventory.

Input:  data/enterprise_applications.csv
Output: output/findings.csv and output/summary.txt
This script reads local CSV data only. It does not connect to Microsoft Entra ID.
"""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "enterprise_applications.csv"
OUTPUT_DIR = ROOT / "output"
FINDINGS = OUTPUT_DIR / "findings.csv"
SUMMARY = OUTPUT_DIR / "summary.txt"

def add(findings, app, severity, category, evidence, action):
    findings.append({
        "app_id": app["app_id"],
        "app_name": app["app_name"],
        "severity": severity,
        "finding": category,
        "evidence": evidence,
        "recommended_action": action,
        "owner_team": app["owner_team"] or "Unassigned",
        "status": "Open",
    })

def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    with INPUT.open(newline="") as f:
        apps = list(csv.DictReader(f))

    findings = []
    for app in apps:
        if not app["owner_team"] or app["owner_status"] in {"Missing", "Departed"}:
            add(findings, app, "High", "Missing or departed application owner",
                f"Owner status: {app['owner_status']}",
                "Assign an accountable owner team and confirm technical and test contacts.")
        if not app["test_contact"]:
            add(findings, app, "Medium", "Missing test contact",
                "No test contact recorded",
                "Add a test contact who can validate SSO changes before production release.")
        if not app["technical_contact"]:
            add(findings, app, "Medium", "Missing technical contact",
                "No technical contact recorded",
                "Add a technical contact who can support SSO changes and outages.")
        if int(app["last_sign_in_days_ago"]) > 90:
            severity = "High" if app["criticality"] in {"Critical", "High"} else "Medium"
            add(findings, app, severity, "No recent sign-in activity",
                f"Last sign-in was {app['last_sign_in_days_ago']} days ago",
                "Confirm whether the integration is still required. Disable or remove if orphaned.")
        cert = app["saml_certificate_expiry_days"]
        if cert and int(cert) <= 30:
            add(findings, app, "High", "SAML certificate expiring soon",
                f"Certificate expires in {cert} days",
                "Schedule certificate rollover with owner and test contact. Validate in test first.")
        elif cert and int(cert) <= 60:
            add(findings, app, "Medium", "SAML certificate expiry approaching",
                f"Certificate expires in {cert} days",
                "Open a change record and schedule certificate rollover.")
        if app["assignment_type"] == "Direct users" and int(app["direct_assigned_users"]) > 0:
            add(findings, app, "Medium", "Direct user assignments",
                f"{app['direct_assigned_users']} users assigned directly",
                "Move access to a governed security group with an owner and access review.")
        if int(app["assigned_groups"]) == 0 and int(app["direct_assigned_users"]) == 0:
            add(findings, app, "Medium", "Active application with no assignments",
                "No assigned groups or direct users",
                "Confirm whether this is an orphaned integration. Remove if not required.")
        if app["protocol"] in {"LDAP", "API key"}:
            add(findings, app, "Medium", "Legacy authentication pattern",
                f"Protocol: {app['protocol']}",
                "Assess migration to SAML or OIDC and document compensating controls.")
        if app["provisioning_method"] == "Manual" and app["criticality"] == "Critical":
            add(findings, app, "High", "Manual provisioning for critical application",
                "Critical application uses manual provisioning",
                "Evaluate SCIM or governed provisioning and add joiner, mover, leaver controls.")

    severity_order = {"High": 0, "Medium": 1, "Low": 2}
    findings.sort(key=lambda x: (severity_order[x["severity"]], x["app_id"], x["finding"]))

    with FINDINGS.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(findings[0].keys()))
        writer.writeheader()
        writer.writerows(findings)

    severity_counts = Counter(x["severity"] for x in findings)
    category_counts = Counter(x["finding"] for x in findings)
    lines = [
        "Identity Application Reconciliation Summary",
        f"Applications reviewed: {len(apps)}",
        f"Total findings: {len(findings)}",
        f"High findings: {severity_counts.get('High', 0)}",
        f"Medium findings: {severity_counts.get('Medium', 0)}",
        "",
        "Findings by category:",
    ]
    lines += [f"- {name}: {count}" for name, count in category_counts.most_common()]
    SUMMARY.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nWrote {FINDINGS.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
