"""Money that goes back to customers: data class and status names."""
from dataclasses import dataclass

STATUSES = ('open', 'approved', 'rejected', 'paid')


@dataclass
class Refund:
    id: int = 0
    booking_id: int = 0
    amount: float = 0.0
    reason: str = ''
    iban: str = ''
    status: str = 'open'
    created: str = ''

    def is_final(self):
        return self.status == 'paid'

    def problems(self):
        """What is wrong with the values, as text for the form. An empty list means nothing."""
        found = []
        if not isinstance(self.booking_id, (int, float)) or self.booking_id < 0:
            found.append('booking id: a number, not below 0')
        if not isinstance(self.amount, (int, float)) or self.amount < 0:
            found.append('amount: a number, not below 0')
        if not isinstance(self.reason, str) or len(self.reason) > 400:
            found.append('reason: text of at most 400 characters')
        if not isinstance(self.iban, str) or len(self.iban) > 34:
            found.append('iban: text of at most 34 characters')
        if self.status not in STATUSES:
            found.append('status: one of ' + ', '.join(STATUSES))
        return found


# headings of the lists on screen and on paper
LABELS = {
    'booking_id': {'screen': 'Booking id', 'paper': 'BOOKING ID', 'width': 12},
    'amount': {'screen': 'Amount', 'paper': 'AMOUNT', 'width': 8},
    'reason': {'screen': 'Reason', 'paper': 'REASON', 'width': 8},
    'iban': {'screen': 'Iban', 'paper': 'IBAN', 'width': 8},
    'status': {'screen': 'Status', 'paper': 'STATUS', 'width': 8},
    'created': {'screen': 'Created', 'paper': 'CREATED', 'width': 9},
}


def headings(place):
    """Headings for `screen` or `paper`, in the order of the columns."""
    return [label[place].ljust(label['width']) for label in LABELS.values()]


def line(record):
    """One refund as a line under these headings."""
    return ' '.join(str(getattr(record, name)).ljust(label['width']) for name, label in LABELS.items())
