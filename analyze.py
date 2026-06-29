import anthropic
import openpyxl
import sys
import os

# quick helper to pull data from the service sheet
def read_excel(path):
    wb = openpyxl.load_workbook(path)
    sheet = wb["Service_Data"]

    data = []
    cols = None
    for r in sheet.iter_rows(values_only=True):
        if cols is None:
            cols = r
            continue
        if any(r):
            data.append(dict(zip(cols, r)))
    return data


def crunch_numbers(data):
    reqs = 0
    served = 0
    hours_list = []
    followups = 0
    categories = {}
    regions = {}
    statuses = {}

    for row in data:
        reqs += row.get("Requests") or 0
        served += row.get("People Served") or 0

        h = row.get("Avg Response Hours")
        if h:
            hours_list.append(h)

        if row.get("Follow-up Needed") == "Yes":
            followups += 1

        cat = row.get("Service Category", "Unknown")
        if cat not in categories:
            categories[cat] = [0, 0]
        categories[cat][0] += row.get("Requests") or 0
        categories[cat][1] += row.get("People Served") or 0

        reg = row.get("Region", "Unknown")
        if reg not in regions:
            regions[reg] = 0
        regions[reg] += row.get("Requests") or 0

        st = row.get("Status", "Unknown")
        statuses[st] = statuses.get(st, 0) + 1

    avg_hrs = round(sum(hours_list) / len(hours_list), 1) if hours_list else 0
    fu_pct = round(followups / len(data) * 100, 1)

    return {
        "requests": reqs,
        "served": served,
        "avg_hours": avg_hrs,
        "followup_pct": fu_pct,
        "categories": categories,
        "regions": regions,
        "statuses": statuses,
        "n": len(data)
    }


def make_prompt(stats):
    # sort categories by volume
    cat_str = "\n".join(
        f"  {c}: {v[0]} requests, {v[1]} people served"
        for c, v in sorted(stats["categories"].items(), key=lambda x: -x[1][0])
    )

    reg_str = "\n".join(
        f"  {r}: {n} requests"
        for r, n in sorted(stats["regions"].items(), key=lambda x: -x[1])
    )

    status_str = "\n".join(
        f"  {s}: {n}" for s, n in stats["statuses"].items()
    )

    return f"""You're helping a small nonprofit write a board update based on their program data.

Period summary:
- Total requests: {stats['requests']}
- People served: {stats['served']}
- Avg response time: {stats['avg_hours']} hours
- Cases needing follow-up: {stats['followup_pct']}%

By service type:
{cat_str}

By region:
{reg_str}

Case statuses:
{status_str}

Write 3-4 short paragraphs a program director could actually send to their board. Be direct, skip the filler words, and highlight anything worth paying attention to. Don't open with "I" or "We are pleased."
"""


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "Shyam_Kobbari_Community_Services_Dashboard.xlsx"

    if not os.path.exists(path):
        print(f"File not found: {path}")
        sys.exit(1)

    print(f"Reading {path}...")
    data = read_excel(path)
    stats = crunch_numbers(data)

    print(f"\n{stats['n']} records loaded")
    print(f"Requests: {stats['requests']}  |  Served: {stats['served']}")
    print(f"Avg response: {stats['avg_hours']}h  |  Follow-up needed: {stats['followup_pct']}%")
    print("\nSending to Claude...\n" + "-"*55)

    client = anthropic.Anthropic()
    msg = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=700,
        messages=[{"role": "user", "content": make_prompt(stats)}]
    )

    print(msg.content[0].text)
    print("-"*55)


if __name__ == "__main__":
    main()
