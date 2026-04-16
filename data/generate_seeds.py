import csv
import random
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path

random.seed(42)

NAMESPACE = uuid.UUID("12345678-1234-5678-1234-567812345678")

CUSTOMERS = [
    ("Acme Corp", "billing@acme.com"),
    ("Globex Industries", "ap@globex.com"),
    ("Initech", "invoices@initech.com"),
    ("Umbrella LLC", "finance@umbrella.co"),
    ("Stark Solutions", "pay@starksolutions.io"),
    ("Wayne Enterprises", "accounts@wayne.biz"),
    ("Hooli Inc", "billing@hooli.tech"),
    ("Pied Piper", "ap@piedpiper.net"),
    ("Soylent Corp", "invoices@soylent.co"),
    ("Cyberdyne Systems", "finance@cyberdyne.ai"),
]

LINE_ITEM_DESCRIPTIONS = [
    "Backend development",
    "Frontend development",
    "API integration",
    "Database optimization",
    "Code review",
    "Architecture consulting",
    "DevOps setup",
    "Security audit",
    "Performance tuning",
    "Technical documentation",
    "QA testing",
    "Cloud migration",
    "Data pipeline work",
    "UI/UX design",
    "Project management",
]

NOTES_OPTIONS = [
    "Net 30 terms",
    "Net 15 terms",
    "Due on receipt",
    "Payment plan agreed",
    "",
    "",
]


def make_id(prefix: str, index: int) -> str:
    return str(uuid.uuid5(NAMESPACE, f"{prefix}-{index}"))


def generate_invoices(count: int = 25) -> list[dict]:
    invoices = []
    base_date = date(2024, 1, 5)

    for i in range(count):
        invoice_id = make_id("invoice", i)
        customer_name, customer_email = random.choice(CUSTOMERS)
        issued = base_date + timedelta(days=random.randint(0, 300))
        due = issued + timedelta(days=random.choice([15, 30, 45, 60]))

        paid_date = ""
        if random.random() < 0.6:
            days_to_pay = random.randint(-5, 40)
            paid = issued + timedelta(days=max(1, days_to_pay))
            paid_date = paid.isoformat()

        created_at = datetime(
            issued.year, issued.month, issued.day,
            random.randint(8, 17), random.randint(0, 59), 0,
        )

        invoices.append({
            "invoice_id": invoice_id,
            "invoice_number": f"INV-2024-{i + 1:04d}",
            "customer_name": customer_name,
            "customer_email": customer_email,
            "issued_date": issued.isoformat(),
            "due_date": due.isoformat(),
            "paid_date": paid_date,
            "currency": "USD",
            "notes": random.choice(NOTES_OPTIONS),
            "created_at": created_at.isoformat(),
        })

    return invoices


def generate_line_items(invoices: list[dict]) -> list[dict]:
    line_items = []
    item_index = 0

    for inv in invoices:
        num_items = random.randint(2, 5)
        for _ in range(num_items):
            line_item_id = make_id("line_item", item_index)
            quantity = round(random.uniform(1, 80), 2)
            unit_price = round(random.choice([75, 100, 125, 150, 175, 200, 250]), 2)
            tax_rate = round(random.choice([0.0, 0.05, 0.08, 0.10]), 2)

            line_items.append({
                "line_item_id": line_item_id,
                "invoice_id": inv["invoice_id"],
                "description": random.choice(LINE_ITEM_DESCRIPTIONS),
                "quantity": f"{quantity:.2f}",
                "unit_price": f"{unit_price:.2f}",
                "tax_rate": f"{tax_rate:.2f}",
                "created_at": inv["created_at"],
            })
            item_index += 1

    return line_items


def write_csv(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    seeds_dir = Path(__file__).parent / "seeds"
    seeds_dir.mkdir(exist_ok=True)

    invoices = generate_invoices()
    line_items = generate_line_items(invoices)

    write_csv(seeds_dir / "raw_invoices.csv", invoices)
    write_csv(seeds_dir / "raw_line_items.csv", line_items)

    print(f"Generated {len(invoices)} invoices and {len(line_items)} line items")
