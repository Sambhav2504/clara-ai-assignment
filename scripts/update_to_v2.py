import json
import re
import sys
from pathlib import Path
from datetime import datetime


def extract_updates(text):
    updates = {}
    lower = text.lower()

    # Business hours
    hours_pattern = r"(\d{1,2}\s?(am|pm))\s?(to|-)\s?(\d{1,2}\s?(am|pm))"
    hours_match = re.search(hours_pattern, lower)
    if hours_match:
        updates["business_hours"] = {
            "days": [],
            "start": hours_match.group(1),
            "end": hours_match.group(4),
            "timezone": ""
        }

    # Integration constraint
    if "never create sprinkler jobs" in lower:
        updates["integration_constraints"] = [
            "Never create sprinkler jobs in ServiceTrade"
        ]

    # Timeout
    timeout_pattern = r"(\d+)\s?seconds"
    timeout_match = re.search(timeout_pattern, lower)
    if timeout_match:
        updates["call_transfer_rules"] = {
            "timeout_seconds": timeout_match.group(1),
            "retry_count": "",
            "failure_message": ""
        }

    # === Generic Service Enrichment ===
    SERVICE_KEYWORDS = {
        "sprinkler": "Sprinkler Systems",
        "alarm": "Alarm Systems",
        "hvac": "HVAC Services",
        "electrical": "Electrical Services",
        "plumbing": "Plumbing Services",
        "maintenance": "Maintenance Services",
        "inspection": "Inspection Services",
        "facility": "Facility Management",
        "refrigeration": "Refrigeration Services"
    }

    detected_services = []
    for keyword, label in SERVICE_KEYWORDS.items():
        if keyword in lower:
            detected_services.append(label)

    if detected_services:
        updates["services_supported"] = detected_services

    # === Generic Emergency Definition ===
    EMERGENCY_KEYWORDS = ["leak", "fire", "alarm", "smoke", "urgent", "outage", "no heat", "system down"]

    detected_emergency = []
    for word in EMERGENCY_KEYWORDS:
        if word in lower:
            detected_emergency.append(word)

    if detected_emergency:
        updates["emergency_definition"] = [
            "Situations involving safety risk or urgent service disruption"
        ]

    # === Generic Non-Emergency Routing Rule ===
    if "schedule" in lower or "callback" in lower:
        updates["non_emergency_routing_rules"] = [
            "Schedule callback during business hours"
        ]

    # === Generic Emergency Routing ===
    routing_pattern = r"(emergency).*?(dispatch|on-call|technician|manager)"
    if re.search(routing_pattern, lower):
        updates["emergency_routing_rules"] = [
            "Emergency calls must be routed immediately to designated contact"
        ]

    return updates


def apply_patch(old_memo, updates):
    changes = []

    for key, new_value in updates.items():
        old_value = old_memo.get(key)

        if old_value != new_value:
            old_memo[key] = new_value
            changes.append(
                f"- {key} changed from {old_value} to {new_value}"
            )

    # Clean resolved unknowns
    if "business_hours" in updates:
        if "questions_or_unknowns" in old_memo:
            old_memo["questions_or_unknowns"] = [
                q for q in old_memo["questions_or_unknowns"]
                if "Business hours" not in q
            ]

    return old_memo, changes


def regenerate_agent_spec(account_id, memo):
    from generate_agent_spec import build_agent_spec

    agent_spec = build_agent_spec(account_id, memo)
    agent_spec["version"] = "v2"

    return agent_spec


def main():
    if len(sys.argv) < 3:
        print("Usage: python update_to_v2.py <account_id> <onboarding_path>")
        sys.exit(1)

    account_id = sys.argv[1]
    onboarding_path = Path(sys.argv[2])

    onboarding_text = onboarding_path.read_text()

    v1_path = Path(f"outputs/accounts/{account_id}/v1/memo.json")
    v2_path = Path(f"outputs/accounts/{account_id}/v2/memo.json")
    v2_path.parent.mkdir(parents=True, exist_ok=True)
    if v2_path.exists():
        print("v2 already exists. Skipping to maintain idempotency.")
        sys.exit(0)
    changes_path = Path(f"outputs/accounts/{account_id}/v2/changes.md")
    agent_spec_path = Path(f"outputs/accounts/{account_id}/v2/agent_spec.json")
    agent_spec_path.parent.mkdir(parents=True, exist_ok=True)

    old_memo = json.loads(v1_path.read_text())

    updates = extract_updates(onboarding_text)

    updated_memo, changes = apply_patch(old_memo, updates)

    # Auto-generate flow summaries
    updated_memo["office_hours_flow_summary"] = (
        "During office hours, calls are handled normally with routing rules applied."
    )

    updated_memo["after_hours_flow_summary"] = (
        "After hours, emergency calls are prioritized and routed to dispatch."
    )

    updated_memo["notes"] = "Updated from onboarding (v2)"

    v2_path.write_text(json.dumps(updated_memo, indent=4))

    # regenerate agent spec
    agent_spec = regenerate_agent_spec(account_id, updated_memo)
    agent_spec_path.write_text(json.dumps(agent_spec, indent=4))

    # changelog
    changelog = f"# Changes from v1 to v2\n\nDate: {datetime.now()}\n\n"
    for change in changes:
        changelog += change + "\n"

    changes_path.write_text(changelog)

    # === TASK TRACKER ===
    task_path = Path(f"outputs/accounts/{account_id}/v2/TASK_TRACKER.md")
    task_content = f"""# Task Created for {account_id}

Status: Onboarding Complete - v2 Agent Ready
Date: {datetime.now()}
Action: Review outputs/accounts/{account_id}/v2/agent_spec.json and import in Retell
Priority: High
Assigned to: Clara Deployment Team
"""
    task_path.write_text(task_content)
    print(f"Task tracker created: {task_path}")

    print("v2 memo, agent spec, and changelog generated successfully.")


if __name__ == "__main__":
    main()