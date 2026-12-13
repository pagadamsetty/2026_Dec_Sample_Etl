import csv
from collections import defaultdict
from datetime import datetime

# 1. EXTRACT - Read raw data
def extract(file_path):
    rows = []
    with open(file_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    print(f"Extracted: {len(rows)} rows")
    return rows

# 2. TRANSFORM - Clean + Aggregate
def transform(rows):
    cleaned = []
    for r in rows:
        # Skip rows with missing amount
        if not r['amount'] or r['amount'].strip() == '':
            continue

        # Clean price: remove $ , spaces
        amount = float(r['amount'].replace('$', '').replace(',', '').strip())
        # Clean customer name
        customer = r['customer'].strip().title()

        cleaned.append({
            'order_id': r['order_id'],
            'customer': customer,
            'product': r['product'].strip().lower(),
            'amount': amount,
            'order_date': r['order_date']
        })

    # Aggregate: total spend per customer
    totals = defaultdict(float)
    counts = defaultdict(int)
    for r in cleaned:
        totals[r['customer']] += r['amount']
        counts[r['customer']] += 1

    result = []
    for customer in totals:
        result.append({
            'customer': customer,
            'total_orders': counts[customer],
            'total_spent': round(totals[customer], 2)
        })

    print(f"Transformed: {len(cleaned)} valid rows -> {len(result)} customers")
    return result

# 3. LOAD - Write output
def load(data, output_path):
    with open(output_path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['customer', 'total_orders', 'total_spent'])
        writer.writeheader()
        writer.writerows(data)
    print(f"Loaded to: {output_path}")

# 4. RUN PIPELINE
def run_pipeline():
    # Create sample input file first
    with open('orders.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['order_id', 'customer', 'product', 'amount', 'order_date'])
        writer.writerow(['1', ' praveena ', 'Laptop', '$1200', '2026-12-01'])
        writer.writerow(['2', 'praveena', 'Mouse', '$25.50', '2026-12-02'])
        writer.writerow(['3', 'Rahul', 'Keyboard', '$75', '2026-12-01'])
        writer.writerow(['4', 'rahul', 'Monitor', '', '2026-12-03'])  # bad row - will be skipped
        writer.writerow(['5', 'Anitha', 'Laptop', '$1,100', '2026-12-02'])

    raw = extract('orders.csv')
    transformed = transform(raw)
    load(transformed, 'customer_summary.csv')
    load(transformed, 'customer_summary_updatedV2.csv')

if __name__ == "__main__":
    run_pipeline()