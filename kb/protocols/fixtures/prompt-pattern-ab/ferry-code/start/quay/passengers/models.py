"""People named on a booking: data class and status names."""
from dataclasses import dataclass

STATUSES = ('listed', 'boarded', 'no_show')


@dataclass
class Passenger:
    id: int = 0
    full_name: str = ''
    booking_id: int = 0
    birth_year: int = 1990
    needs_assistance: bool = False
    nationality: str = ''
    status: str = 'listed'
    created: str = ''

    def is_final(self):
        return self.status == 'no_show'

    def problems(self):
        """What is wrong with the values, as text for the form. An empty list means nothing."""
        found = []
        if not isinstance(self.full_name, str) or len(self.full_name) > 120:
            found.append('full name: text of at most 120 characters')
        if not isinstance(self.booking_id, (int, float)) or self.booking_id < 0:
            found.append('booking id: a number, not below 0')
        if not isinstance(self.birth_year, (int, float)) or self.birth_year < 0:
            found.append('birth year: a number, not below 0')
        if self.needs_assistance not in (True, False):
            found.append('needs assistance: yes or no')
        if not isinstance(self.nationality, str) or len(self.nationality) > 80:
            found.append('nationality: text of at most 80 characters')
        if self.status not in STATUSES:
            found.append('status: one of ' + ', '.join(STATUSES))
        return found


# headings of the lists on screen and on paper
LABELS = {
    'full_name': {'screen': 'Full name', 'paper': 'FULL NAME', 'width': 11},
    'booking_id': {'screen': 'Booking id', 'paper': 'BOOKING ID', 'width': 12},
    'birth_year': {'screen': 'Birth year', 'paper': 'BIRTH YEAR', 'width': 12},
    'needs_assistance': {'screen': 'Needs assistance', 'paper': 'NEEDS ASSISTANCE', 'width': 18},
    'nationality': {'screen': 'Nationality', 'paper': 'NATIONALITY', 'width': 13},
    'status': {'screen': 'Status', 'paper': 'STATUS', 'width': 8},
    'created': {'screen': 'Created', 'paper': 'CREATED', 'width': 9},
}


def headings(place):
    """Headings for `screen` or `paper`, in the order of the columns."""
    return [label[place].ljust(label['width']) for label in LABELS.values()]


def line(record):
    """One passenger as a line under these headings."""
    return ' '.join(str(getattr(record, name)).ljust(label['width']) for name, label in LABELS.items())
