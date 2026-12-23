"""Meals ordered per sailing: data class and status names."""
from dataclasses import dataclass

STATUSES = ('planned', 'ordered', 'delivered')


@dataclass
class MealOrder:
    id: int = 0
    sailing_id: int = 0
    meals: int = 0
    vegetarian: int = 0
    unit_price: float = 0.0
    status: str = 'planned'
    created: str = ''

    def is_final(self):
        return self.status == 'delivered'

    def problems(self):
        """What is wrong with the values, as text for the form. An empty list means nothing."""
        found = []
        if not isinstance(self.sailing_id, (int, float)) or self.sailing_id < 0:
            found.append('sailing id: a number, not below 0')
        if not isinstance(self.meals, (int, float)) or self.meals < 0:
            found.append('meals: a number, not below 0')
        if not isinstance(self.vegetarian, (int, float)) or self.vegetarian < 0:
            found.append('vegetarian: a number, not below 0')
        if not isinstance(self.unit_price, (int, float)) or self.unit_price < 0:
            found.append('unit price: a number, not below 0')
        if self.status not in STATUSES:
            found.append('status: one of ' + ', '.join(STATUSES))
        return found


# headings of the lists on screen and on paper
LABELS = {
    'sailing_id': {'screen': 'Sailing id', 'paper': 'SAILING ID', 'width': 12},
    'meals': {'screen': 'Meals', 'paper': 'MEALS', 'width': 8},
    'vegetarian': {'screen': 'Vegetarian', 'paper': 'VEGETARIAN', 'width': 12},
    'unit_price': {'screen': 'Unit price', 'paper': 'UNIT PRICE', 'width': 12},
    'status': {'screen': 'Status', 'paper': 'STATUS', 'width': 8},
    'created': {'screen': 'Created', 'paper': 'CREATED', 'width': 9},
}


def headings(place):
    """Headings for `screen` or `paper`, in the order of the columns."""
    return [label[place].ljust(label['width']) for label in LABELS.values()]


def line(record):
    """One meal order as a line under these headings."""
    return ' '.join(str(getattr(record, name)).ljust(label['width']) for name, label in LABELS.items())
