# engine/display.py
def print_table(rows, attributes=None):
    if not rows:
        print("No rows found.")
        return

    if not attributes:
        attributes = list(rows[0].keys())

    # Calculate max width per column
    col_widths = {}
    for col in attributes:
        max_len = max(len(str(r.get(col,''))) for r in rows)
        col_widths[col] = max(max_len, len(col))

    # Print header
    header = " | ".join(col.ljust(col_widths[col]) for col in attributes)
    print(header)
    print("-" * len(header))

    # Print rows
    for r in rows:
        row_str = " | ".join(str(r.get(col,'')).ljust(col_widths[col]) for col in attributes)
        print(row_str)
