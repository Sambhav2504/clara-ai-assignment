import json
import re
import sys
from pathlib import Path


def extract_business_hours(text):
    patterns = [
        r"(\d{1,2}\s?(am|pm))\s?(to|-)\s?(\d{1,2}\s?(am|pm))",
        r"open\sfrom\s(\d{1,2}\s?(am|pm))\s?(to|-)\s?(\d{1,2}\s?(am|pm))",
    ]

    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            return {
                "days": [],
                "start": match.group(1),
                "end": match.group(4),
                "timezone": ""
            }
    return None


def extract_company_name(text):
    patterns = [
        r"welcome to\s(.+?)(\.|\n)",
        r"this is\s(.+?)(\.|\n)",
        r"you've reached\s(.+?)(\.|\n)"
    ]

    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            return match.group(1).strip().title()

    return ""


def extract_services(text):
    SERVICE_KEYWORDS = {
        "sprinkler": "Sprinkler Systems",
        "alarm": "Alarm Systems",
        "hvac": "HVAC Services",
        "electrical": "Electrical Services",
        "plumbing": "Plumbing Services",
        "maintenance": "Maintenance Services",
        "inspection": "Inspection Services",
        "facility": "Facility Management",
        "refrigeration": "Refrigeration Services",
        "security": "Security Systems"
    }

    services = []
    lower = text.lower()

    for keyword, label in SERVICE_KEYWORDS.items():
        if keyword in lower:
            services.append(label)

    return services


def extract_emergency_definition(text):
    triggers = []
    keywords = ["leak", "alarm going off", "fire", "smoke", "urgent"]
    for word in keywords:
        if word in text.lower():
            triggers.append(word)
    return triggers


def build_memo(account_id, transcript):
    business_hours = extract_business_hours(transcript)
    company_name = extract_company_name(transcript)
    services = extract_services(transcript)
    emergency_definition = extract_emergency_definition(transcript)

    questions = []

    if not business_hours:
        questions.append("Business hours not clearly specified")

    memo = {
        "account_id": account_id,
        "company_name": company_name,
        "business_hours": business_hours if business_hours else {},
        "office_address": "",
        "services_supported": services,
        "emergency_definition": emergency_definition,
        "emergency_routing_rules": [],
        "non_emergency_routing_rules": [],
        "call_transfer_rules": {
            "timeout_seconds": "",
            "retry_count": "",
            "failure_message": ""
        },
        "integration_constraints": [],
        "after_hours_flow_summary": "",
        "office_hours_flow_summary": "",
        "questions_or_unknowns": questions,
        "notes": "Generated from demo transcript (v1)"
    }

    return memo


def main():
    if len(sys.argv) < 3:
        print("Usage: python extract_memo.py <account_id> <transcript_path>")
        sys.exit(1)

    account_id = sys.argv[1]
    transcript_path = Path(sys.argv[2])

    transcript = transcript_path.read_text()

    memo = build_memo(account_id, transcript)

    output_path = Path(f"outputs/accounts/{account_id}/v1/memo.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(memo, indent=4))

    print(f"Memo generated at {output_path}")


if __name__ == "__main__":
    main()