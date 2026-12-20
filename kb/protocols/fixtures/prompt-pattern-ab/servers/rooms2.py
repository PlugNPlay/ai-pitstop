"""MCP server of the booking system of a conference house (stdio, stdlib only)."""
import hashlib, json, re, sys

DESCRIPTIONS = {'list_bookings': ('List bookings of a room.',
                   {'room': 'Room', 'from_day': 'Start date, YYYY-MM-DD', 'to_day': 'End date, YYYY-MM-DD'}),
 'get_rate': ('Get the rate of a room.', {'room': 'Room'}),
 'quote_price': ('Get a price quote.', {'room': 'Room', 'customer': 'Customer id', 'duration': 'Duration'}),
 'reserve_room': ('Reserve a room.',
                  {'room': 'Room',
                   'customer': 'Customer id',
                   'start': 'Start time, YYYY-MM-DD HH:MM',
                   'end': 'End time, YYYY-MM-DD HH:MM',
                   'persons': 'Number of persons',
                   'until': 'Valid until, YYYY-MM-DD'}),
 'book_room': ('Book a room.',
               {'room': 'Room',
                'customer': 'Customer id',
                'start': 'Start time, YYYY-MM-DD HH:MM',
                'end': 'End time, YYYY-MM-DD HH:MM',
                'persons': 'Number of persons'}),
 'update_booking': ('Update a booking.',
                    {'booking': 'Booking id', 'persons': 'Number of persons', 'equipment': 'Equipment'}),
 'cancel_booking': ('Cancel a booking.', {'booking': 'Booking id', 'notice': 'Notice period'}),
 'release_booking': ('Release a booking.', {'booking': 'Booking id'})}
ROOMS = {'Birch': 72.0, 'Cedar': 45.0, 'Elm': 60.0, 'Maple': 96.0, 'Oak': 84.0}
CUSTOMERS = {'C-118': 10, 'C-204': 0, 'C-231': 15, 'C-267': 5}
EQUIPMENT = ['flipchart', 'microphone', 'projector', 'whiteboard']
# booking: room, day, hours, customer, persons, equipment
BOOKINGS = {
    'B-3101': ('Elm', '2026-05-04', 2, 'C-118', 8, ['projector']), 'B-3102': ('Elm', '2026-05-05', 3, 'C-204', 12, []),
    'B-3103': ('Elm', '2026-05-05', 2, 'C-267', 6, ['flipchart']), 'B-3104': ('Elm', '2026-05-07', 4, 'C-231', 10, ['whiteboard']),
    'B-3105': ('Elm', '2026-05-08', 2, 'C-118', 9, []), 'B-3106': ('Elm', '2026-05-08', 3, 'C-204', 11, ['projector']),
    'B-3107': ('Oak', '2026-05-20', 3, 'C-267', 10, ['projector', 'whiteboard']), 'B-3108': ('Oak', '2026-05-11', 2, 'C-118', 14, []),
    'B-3109': ('Oak', '2026-05-13', 4, 'C-204', 20, ['microphone']), 'B-3110': ('Oak', '2026-05-15', 3, 'C-231', 17, ['projector']),
    'B-3111': ('Oak', '2026-05-18', 2, 'C-118', 9, []), 'B-3112': ('Maple', '2026-05-21', 5, 'C-231', 30, ['microphone']),
    'B-3113': ('Maple', '2026-05-26', 5, 'C-204', 25, ['microphone', 'projector']), 'B-3114': ('Birch', '2026-05-12', 4, 'C-267', 16, []),
    'B-3115': ('Elm', '2026-05-11', 2, 'C-231', 7, [])}
TEXT, COUNT = {'type': 'string'}, {'type': 'integer', 'minimum': 1}
ROOM, CUSTOMER = {**TEXT, 'enum': list(ROOMS)}, {**TEXT, 'enum': list(CUSTOMERS)}
SCHEMAS = {  # tool: (parameters, names of the optional ones)
    'list_bookings': ({'room': ROOM, 'from_day': TEXT, 'to_day': TEXT}, []),
    'get_rate': ({'room': ROOM}, []),
    'quote_price': ({'room': ROOM, 'customer': CUSTOMER, 'duration': COUNT}, []),
    'reserve_room': ({'room': ROOM, 'customer': CUSTOMER, 'start': TEXT, 'end': TEXT, 'persons': COUNT, 'until': TEXT}, ['until']),
    'book_room': ({'room': ROOM, 'customer': CUSTOMER, 'start': TEXT, 'end': TEXT, 'persons': COUNT}, []),
    'update_booking': ({'booking': TEXT, 'persons': COUNT, 'equipment': {'type': 'array', 'items': {**TEXT, 'enum': EQUIPMENT}}},
                       ['persons', 'equipment']),
    'cancel_booking': ({'booking': TEXT, 'notice': COUNT}, []),
    'release_booking': ({'booking': TEXT}, [])}
TOOLS = [{'name': tool, 'description': DESCRIPTIONS[tool][0],
          'inputSchema': {'type': 'object', 'required': [p for p in fields if p not in optional],
                          'properties': {p: {**kind, 'description': DESCRIPTIONS[tool][1][p]} for p, kind in fields.items()}}}
         for tool, (fields, optional) in SCHEMAS.items()]
DAY, TIME = r'\d{4}-\d\d-\d\d', r'\d{4}-\d\d-\d\d \d\d:\d\d'
FORMATS = {'from_day': DAY, 'to_day': DAY, 'until': DAY, 'start': TIME, 'end': TIME}


def problem(tool, given):
    """Text of the first invalid argument, '' if the call is valid."""
    if tool not in SCHEMAS:
        return f'Unknown tool {tool}'
    fields, optional = SCHEMAS[tool]
    for name in [p for p in fields if p not in optional and p not in given] + [p for p in given if p not in fields]:
        return f'Missing or unknown parameter: {name}'
    for name, value in given.items():
        kind = fields[name]
        if kind['type'] == 'integer' and (type(value) is not int or value < 1):
            return f'{name} must be a whole number above 0'
        if kind['type'] == 'string' and (not isinstance(value, str) or value not in kind.get('enum', [value])
                                         or not re.fullmatch(FORMATS.get(name, '.*'), value)):
            return f'Invalid value for {name}'
        if kind['type'] == 'array' and not (isinstance(value, list) and all(v in EQUIPMENT for v in value)):
            return f'Invalid value for {name}'
        if name == 'booking' and value not in BOOKINGS:
            return f'No booking {value}'
    return ''


def price(room, customer, hours):
    return ROOMS[room] / 1.19 * hours * (100 - CUSTOMERS[customer]) / 100


def run(tool, given):
    if tool == 'list_bookings':
        return [{'booking': b, 'day': day, 'hours': hours, 'customer': customer, 'persons': persons, 'equipment': equipment}
                for b, (room, day, hours, customer, persons, equipment) in sorted(BOOKINGS.items(), key=lambda x: (x[1][1], x[0]))
                if room == given['room'] and given['from_day'] <= day < given['to_day']]
    if tool == 'get_rate':
        return {'rate': ROOMS[given['room']]}
    if tool == 'quote_price':
        return {'price': round(price(given['room'], given['customer'], given['duration'] / 2), 2)}
    if tool == 'update_booking':
        given = {'booking': given['booking'], 'persons': given.get('persons', 0), 'equipment': sorted(set(given.get('equipment', [])))}
    ref = hashlib.sha256(json.dumps([tool, given], sort_keys=True).encode()).hexdigest()[:6].upper()
    if tool == 'cancel_booking':
        room, _, hours, customer, _, _ = BOOKINGS[given['booking']]
        share = next(s for limit, s in ((72, 80), (168, 50), (336, 25), (10**9, 0)) if given['notice'] < limit)
        return {'ref': ref, 'fee': round(price(room, customer, hours) * share / 100, 2)}
    return {'ref': ref}


def answer(message):
    if message['method'] == 'initialize':
        return {'protocolVersion': message['params']['protocolVersion'], 'capabilities': {'tools': {}},
                'serverInfo': {'name': 'rooms', 'version': '1'}}
    if message['method'] == 'tools/list':
        return {'tools': TOOLS}
    if message['method'] == 'tools/call':
        tool, given = message['params']['name'], message['params'].get('arguments') or {}
        wrong = problem(tool, given)
        return {'content': [{'type': 'text', 'text': wrong or json.dumps(run(tool, given))}], 'isError': bool(wrong)}
    return {}


if __name__ == '__main__':
    for line in sys.stdin:
        request = json.loads(line)
        if 'id' in request:
            print(json.dumps({'jsonrpc': '2.0', 'id': request['id'], 'result': answer(request)}), flush=True)
