"""MCP server of a freight depot with 50 tools (stdio, stdlib only). No task of a pack needs it: it stands for a connected
service that is not used in this session. Calls are answered, but there is no data behind them."""
import json, sys

THINGS = {'shipment': 'a shipment that enters or leaves the depot', 'pallet': 'a pallet stored in the depot',
          'dock': 'a loading dock and its time slots', 'truck': 'a truck that is announced or on the yard',
          'driver': 'a driver with access to the yard', 'seal': 'a customs seal on a container',
          'forklift': 'a forklift and its battery state', 'shift': 'a work shift of the depot crew',
          'inspection': 'a safety inspection of a storage zone', 'damage_report': 'a report about damaged freight'}
TEXT = {'type': 'string'}
ACTIONS = {
    'get': ('Read one record: {}. Returns all fields, the time of the last change and who made it. Use it when the id is known.',
            {'id': {**TEXT, 'description': 'Id of the record, for example D-2041.'},
             'include_history': {'type': 'boolean', 'description': 'Also return all earlier versions of the record.'}}, ['id']),
    'search': ('Search records of this kind: {}. Returns at most `limit` records, newest first, without their history.',
               {'query': {**TEXT, 'description': 'Words that must appear in any field of the record.'},
                'zone': {**TEXT, 'enum': ['north', 'south', 'yard', 'cold'], 'description': 'Only records of this zone.'},
                'limit': {'type': 'integer', 'minimum': 1, 'maximum': 200, 'description': 'Most records to return.'}}, ['query']),
    'create': ('Create a new record: {}. Returns the id of the new record. Fails if an open record with the same reference exists.',
               {'reference': {**TEXT, 'description': 'Reference of the freight company, unique among open records.'},
                'zone': {**TEXT, 'enum': ['north', 'south', 'yard', 'cold'], 'description': 'Zone the record belongs to.'},
                'note': {**TEXT, 'description': 'Free text for the depot crew.'}}, ['reference', 'zone']),
    'update': ('Change fields of an existing record: {}. Fields that are not given stay as they are. Returns the new version.',
               {'id': {**TEXT, 'description': 'Id of the record to change.'},
                'state': {**TEXT, 'enum': ['planned', 'active', 'blocked', 'done'], 'description': 'New state of the record.'},
                'note': {**TEXT, 'description': 'Replaces the free text for the depot crew.'}}, ['id']),
    'archive': ('Close and archive a record: {}. It stays readable but can no longer be changed. Needs a reason for the audit log.',
                {'id': {**TEXT, 'description': 'Id of the record to archive.'},
                 'reason': {**TEXT, 'description': 'Reason that is written to the audit log.'}}, ['id', 'reason'])}
TOOLS = [{'name': f'{action}_{thing}', 'description': text.format(meaning),
          'inputSchema': {'type': 'object', 'properties': fields, 'required': required}}
         for thing, meaning in THINGS.items() for action, (text, fields, required) in ACTIONS.items()]


def answer(message):
    if message['method'] == 'initialize':
        return {'protocolVersion': message['params']['protocolVersion'], 'capabilities': {'tools': {}},
                'serverInfo': {'name': 'depot', 'version': '1'}}
    if message['method'] == 'tools/list':
        return {'tools': TOOLS}
    if message['method'] == 'tools/call':
        return {'content': [{'type': 'text', 'text': 'No such record in the depot.'}], 'isError': True}
    return {}


if __name__ == '__main__':
    for line in sys.stdin:
        request = json.loads(line)
        if 'id' in request:
            print(json.dumps({'jsonrpc': '2.0', 'id': request['id'], 'result': answer(request)}), flush=True)
