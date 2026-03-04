import os
from pathlib import Path
import subprocess

INPUT_DIR = Path("inputs")

def run_demo(account_id, demo_file):
    subprocess.run([
        "python",
        "scripts/extract_memo.py",
        account_id,
        str(demo_file)
    ])

    subprocess.run([
        "python",
        "scripts/generate_agent_spec.py",
        account_id
    ])

def run_onboarding(account_id, onboarding_file):
    subprocess.run([
        "python",
        "scripts/update_to_v2.py",
        account_id,
        str(onboarding_file)
    ])

def main():
    for file in INPUT_DIR.glob("demo_*.txt"):
        account_id = file.stem.replace("demo_", "")
        account_id = account_id.replace("_", "-").title()

        print(f"\nProcessing Demo: {account_id}")
        run_demo(account_id, file)

        onboarding_file = INPUT_DIR / f"onboarding_{file.stem.replace('demo_', '')}.txt"

        if onboarding_file.exists():
            print(f"Processing Onboarding: {account_id}")
            run_onboarding(account_id, onboarding_file)
        else:
            print("No onboarding file found.")
    
    subprocess.run(["python", "scripts/generate_summary.py"])

if __name__ == "__main__":
    main()