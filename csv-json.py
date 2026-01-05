import csv
import json

# Input CSVs
projects_csv = "data/cncf/cncf-projects.csv"  # technical project info
items_csv = "data/cncf/cncf-items.csv"        # org / member info

# Output JSON
output_json = "cncf_projects_clean.json"

# Mapping from subcategory to top stack
subcategory_to_stack = {
    # 1. App Definition and Development
    "Application Definition": "App Definition and Development",
    "Image Build": "App Definition and Development",
    "Continuous Integration & Delivery": "App Definition and Development",
    "Database": "App Definition and Development",
    "Streaming & Messaging": "App Definition and Development",

    # 2. Observability and Analysis
    "Chaos Engineering": "Observability and Analysis",
    "Continuous Optimization": "Observability and Analysis",
    "Feature Flagging": "Observability and Analysis",
    "Observability": "Observability and Analysis",

    # 3. Orchestration & Management
    "API Gateway": "Orchestration & Management",
    "Coordination & Service Discovery": "Orchestration & Management",
    "Remote Procedure Call": "Orchestration & Management",
    "Scheduling & Orchestration": "Orchestration & Management",
    "Service Mesh": "Orchestration & Management",
    "Service Proxy": "Orchestration & Management",

    # 4. Provisioning
    "Automation & Configuration": "Provisioning",
    "Container Registry": "Provisioning",
    "Key Management": "Provisioning",
    "Security & Compliance": "Provisioning",

    # 5. RUNTIME
    "Cloud Native Network": "RUNTIME",
    "Cloud Native Storage": "RUNTIME",
    "Container Runtime": "RUNTIME",
}

projects = []

# Step 1: Read projects CSV
with open(projects_csv, newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        project = {
            "name": row.get("project_name"),
            "maturity": row.get("maturity"),
            "tags": row.get("tag").split(",") if row.get("tag") else [],
            "accepted_date": row.get("accepted_date"),
            "sandbox_date": row.get("sandbox_date"),
            "incubating_date": row.get("incubating_date"),
            "graduated_date": row.get("graduated_date"),
            "archived_date": row.get("archived_date"),
            "num_security_audits": int(row.get("num_security_audits") or 0),
            "last_security_audit_date": row.get("last_security_audit_date"),
            # fields to be filled from items CSV
            "organization": None,
            "category": None,
            "subcategory": None,
            "top_category": None,
            "description": None,
            "homepage": None,
            "github_repo": None,
            "github_stars": None
        }
        projects.append(project)

# Step 2: Merge info from items CSV
try:
    with open(items_csv, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        # create map by lowercased name for easy matching
        items_map = {row['name'].lower(): row for row in reader}
        for proj in projects:
            key = proj['name'].lower() if proj['name'] else ""
            if key in items_map:
                item = items_map[key]
                proj['organization'] = item.get('organization')
                proj['category'] = item.get('category')
                # determine top_category based on mapping
                proj['top_category'] = subcategory_to_stack.get(
                    item.get('subcategory'), "Other"
                )
                proj['description'] = item.get('description')
                proj['homepage'] = item.get('homepage')
                proj['github_repo'] = item.get('github_repo')
                proj['github_stars'] = int(item.get('github_stars') or 0)
except FileNotFoundError:
    print(f"{items_csv} not found, skipping merge")

# Step 3: Save merged JSON
with open(output_json, "w", encoding='utf-8') as f:
    json.dump(projects, f, indent=2)

print(f"Saved {len(projects)} CNCF projects to {output_json}")

