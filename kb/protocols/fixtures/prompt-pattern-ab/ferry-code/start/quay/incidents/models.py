"""Reports about accidents and damage: data class and status names."""
from dataclasses import dataclass

STATUSES = ('reported', 'under_review', 'closed')


@dataclass
class Incident:
    id: int = 0
    sailing_id: int = 0
    severity: int = 1
    summary: str = ''
    reported_by: str = ''
    status: str = 'reported'
    created: str = ''

    def is_final(self):
        return self.status == 'closed'

    def problems(self):
        """What is wrong with the values, as text for the form. An empty list means nothing."""
        found = []
        if not isinstance(self.sailing_id, (int, float)) or self.sailing_id < 0:
            found.append('sailing id: a number, not below 0')
        if not isinstance(self.severity, (int, float)) or self.severity < 0:
            found.append('severity: a number, not below 0')
        if not isinstance(self.summary, str) or len(self.summary) > 2000:
            found.append('summary: text of at most 2000 characters')
        if not isinstance(self.reported_by, str) or len(self.reported_by) > 80:
            found.append('reported by: text of at most 80 characters')
        if self.status not in STATUSES:
            found.append('status: one of ' + ', '.join(STATUSES))
        return found


# headings of the lists on screen and on paper
LABELS = {
    'sailing_id': {'screen': 'Sailing id', 'paper': 'SAILING ID', 'width': 12},
    'severity': {'screen': 'Severity', 'paper': 'SEVERITY', 'width': 10},
    'summary': {'screen': 'Summary', 'paper': 'SUMMARY', 'width': 9},
    'reported_by': {'screen': 'Reported by', 'paper': 'REPORTED BY', 'width': 13},
    'status': {'screen': 'Status', 'paper': 'STATUS', 'width': 8},
    'created': {'screen': 'Created', 'paper': 'CREATED', 'width': 9},
}


def headings(place):
    """Headings for `screen` or `paper`, in the order of the columns."""
    return [label[place].ljust(label['width']) for label in LABELS.values()]


def line(record):
    """One incident as a line under these headings."""
    return ' '.join(str(getattr(record, name)).ljust(label['width']) for name, label in LABELS.items())


SEVERITY = {1: 'minor', 2: 'moderate', 3: 'serious', 4: 'severe'}
