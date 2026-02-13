"""
computeSales.py - Computes total sales cost from a price catalogue
and a sales record.

Usage:
    python computeSales.py priceCatalogue.json salesRecord.json
"""

import json
import sys


def load_json_file(filepath):
    """Load and parse a JSON file. Returns None if the file cannot be read."""
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"ERROR: File not found -> {filepath}")
        return None
    except json.JSONDecodeError as error:
        print(f"ERROR: Invalid JSON format in {filepath} -> {error}")
        return None


def build_price_catalogue(catalogue_data):
    """Build a dictionary mapping product title to its price."""
    price_map = {}
    for item in catalogue_data:
        title = item.get("title")
        price = item.get("price")
        if title is None or price is None:
            print(
                f"WARNING: Skipping catalogue item with "
                f"missing data -> {item}"
            )
            continue
        price_map[title] = price
    return price_map


def compute_total_sales(sales_data, price_map):
    """
    Compute total cost for all sales.
    Returns the grand total and a list of per-sale detail lines.
    """
    grand_total = 0.0
    details = []
    errors = []

    for record in sales_data:
        sale_id = record.get("SALE_ID", "N/A")
        date = record.get("SALE_Date", "N/A")
        product = record.get("Product")
        quantity = record.get("Quantity")

        if product is None or quantity is None:
            msg = (
                f"ERROR: Sale record with missing fields "
                f"(SALE_ID={sale_id}) -> {record}"
            )
            print(msg)
            errors.append(msg)
            continue

        if not isinstance(quantity, (int, float)):
            msg = (
                f"ERROR: Invalid quantity ({quantity}) for product "
                f"'{product}' in SALE_ID={sale_id}. Skipping."
            )
            print(msg)
            errors.append(msg)
            continue

        if product not in price_map:
            msg = (
                f"ERROR: Product '{product}' not found in catalogue "
                f"(SALE_ID={sale_id}). Skipping."
            )
            print(msg)
            errors.append(msg)
            continue

        price = price_map[product]
        line_total = price * quantity
        grand_total += line_total

        details.append({
            "SALE_ID": sale_id,
            "Date": date,
            "Product": product,
            "Quantity": quantity,
            "Unit Price": price,
            "Line Total": line_total,
        })

    return grand_total, details, errors


def format_results(grand_total, details, errors):
    """Format computation results into a human-readable string."""
    separator = "=" * 65
    thin_sep = "-" * 65
    lines = []

    lines.append(separator)
    lines.append("               SALES RESULTS REPORT")
    lines.append(separator)
    lines.append(
        f"{'SALE_ID':<10} {'Date':<12} {'Product':<25} "
        f"{'Qty':>5} {'Price':>8} {'Total':>10}"
    )
    lines.append(thin_sep)

    for row in details:
        lines.append(
            f"{str(row['SALE_ID']):<10} {row['Date']:<12} "
            f"{row['Product']:<25} "
            f"{str(row['Quantity']):>5} "
            f"{row['Unit Price']:>8.2f} "
            f"{row['Line Total']:>10.2f}"
        )

    lines.append(separator)
    lines.append(f"{'GRAND TOTAL COST:':>55} {grand_total:>10.2f}")
    lines.append(separator)

    if errors:
        lines.append("")
        lines.append(f"  {len(errors)} error(s) were found and skipped:")
        for err in errors:
            lines.append(f"  {err}")
        lines.append(thin_sep)

    return "\n".join(lines)


def save_results(content, output_file="SalesResults.txt"):
    """Save the formatted results to a text file."""
    try:
        with open(output_file, "w", encoding="utf-8") as file:
            file.write(content)
        print(f"\nResults saved to: {output_file}")
    except OSError as error:
        print(f"ERROR: Could not write output file -> {error}")


def main():
    """Main entry point for computeSales.py."""
    if len(sys.argv) != 3:
        print(
            "Usage: python computeSales.py "
            "priceCatalogue.json salesRecord.json"
        )
        sys.exit(1)

    catalogue_file = sys.argv[1]
    sales_file = sys.argv[2]

    catalogue_data = load_json_file(catalogue_file)
    if catalogue_data is None:
        sys.exit(1)

    sales_data = load_json_file(sales_file)
    if sales_data is None:
        sys.exit(1)

    price_map = build_price_catalogue(catalogue_data)
    grand_total, details, errors = compute_total_sales(sales_data, price_map)
    report = format_results(grand_total, details, errors)

    print(report)
    save_results(report)


if __name__ == "__main__":
    main()