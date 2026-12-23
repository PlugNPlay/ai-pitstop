"""Rows as text."""
import csv
import io


def as_csv(rows):
    out = io.StringIO()
    if rows:
        writer = csv.DictWriter(out, list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return out.getvalue()


def as_text(rows):
    if not rows:
        return ''
    width = {key: max(len(key), *(len(str(row[key])) for row in rows)) for key in rows[0]}
    lines = ['  '.join(key.ljust(width[key]) for key in width)]
    lines += ['  '.join(str(row[key]).ljust(width[key]) for key in width) for row in rows]
    return '\n'.join(lines)
