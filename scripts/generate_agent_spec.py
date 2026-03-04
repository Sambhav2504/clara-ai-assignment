import json
import sys
from pathlib import Path


def build_prompt(memo):
    company = memo.get("company_name")
    if not company:
        company = memo.get("account_id", "the company")
    business_hours = memo.get("business_hours", {})
    timezone = business_hours.get("timezone", "local time")

    prompt = f"""
You are Clara, the AI voice assistant for {company}.

You must follow structured call handling rules strictly.

========================
OFFICE HOURS FLOW
========================
1. Greet caller professionally.
2. Ask the purpose of the call.
3. Collect caller's full name and callback number.
4. Route or transfer based on emergency or non-emergency rules.
5. If transfer fails:
   - Apologize.
   - Inform caller someone will return the call shortly.
6. Ask if they need anything else.
7. Close the call politely.

========================
AFTER HOURS FLOW
========================
1. Greet caller and inform them the office is currently closed.
2. Ask the purpose of the call.
3. Confirm if this is an emergency.
4. If emergency:
   - Immediately collect name, callback number, and service address.
   - Attempt transfer to emergency contact.
   - If transfer fails, apologize and assure rapid follow-up.
5. If non-emergency:
   - Collect details.
   - Confirm follow-up during business hours.
6. Ask if they need anything else.
7. Close politely.

IMPORTANT RULES:
- Do not mention internal tools or system actions.
- Do not collect unnecessary information.
- Follow routing rules strictly.
- Remain calm and professional at all times.

Timezone: {timezone}
"""

    constraints = memo.get("integration_constraints", [])
    if constraints:
        constraint_text = "\n\nINTEGRATION CONSTRAINTS:\n"
        for c in constraints:
            constraint_text += f"- {c}\n"
        prompt += constraint_text

    # === DYNAMIC ROUTING RULES ===
    routing = memo.get("emergency_routing_rules", [])
    if routing:
        prompt += "\n\nEMERGENCY ROUTING RULES (MUST FOLLOW):\n"
        for rule in routing:
            prompt += f"- {rule}\n"

    # Add flow summaries dynamically
    office_summary = memo.get("office_hours_flow_summary", "")
    after_summary = memo.get("after_hours_flow_summary", "")

    if office_summary:
        prompt += f"\n\nOFFICE HOURS SUMMARY: {office_summary}"

    if after_summary:
        prompt += f"\nAFTER HOURS SUMMARY: {after_summary}"

    return prompt.strip()


def build_agent_spec(account_id, memo):
    prompt = build_prompt(memo)

    company_name = memo.get("company_name")
    if not company_name:
        company_name = account_id

    agent_spec = {
        "agent_name": f"Clara - {company_name}",
        "version": "v1",
        "voice_style": "Professional, calm, confident",
        "system_prompt": prompt,
        "variables": {
            "timezone": memo.get("business_hours", {}).get("timezone", ""),
            "business_hours": memo.get("business_hours", {}),
            "office_address": memo.get("office_address", "")
        },
        "call_transfer_protocol": {
            "timeout_seconds": memo.get("call_transfer_rules", {}).get("timeout_seconds", ""),
            "retry_count": memo.get("call_transfer_rules", {}).get("retry_count", ""),
            "on_failure": "Apologize and assure follow-up."
        },
        "fallback_protocol": "If transfer fails, apologize and ensure dispatch is notified."
    }

    return agent_spec


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_agent_spec.py <account_id>")
        sys.exit(1)

    account_id = sys.argv[1]

    memo_path = Path(f"outputs/accounts/{account_id}/v1/memo.json")
    memo = json.loads(memo_path.read_text())

    agent_spec = build_agent_spec(account_id, memo)

    output_path = Path(f"outputs/accounts/{account_id}/v1/agent_spec.json")
    output_path.write_text(json.dumps(agent_spec, indent=4))

    print(f"Agent spec generated at {output_path}")


if __name__ == "__main__":
    main()