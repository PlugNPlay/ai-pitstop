"""MCP server of a pottery kiln with two tools (stdio, stdlib only): open_batch shows the first order, fire fires the open one.
One process fires one batch. The result of each order goes to log/batch-N.csv in the working directory, without the settings."""
import base64, json, sys, zlib
from pathlib import Path

DATA = json.loads(zlib.decompress(base64.b64decode('eNqtl01v2zAMhv+Lzj5I8ofsXHMeFizALoEPXuImXb26sJMOW5D/PolyHUmWqXjoJSgRVX3Ely/JXkl/eT73ZHUl39pD9UpWZEMFicj3unmBIJbB1/7cVRAlMvry3ME5xmTwVEOwpSo4XPoXCHIZnNrX+o+K4FzfVOcavlNX/Gh/NzJY00wGPy9H+FkdexuOrRmV0XvVQ0ALcpO/VJ33p1qy7nZXsm8qdTlgRuTYVH/VSQCQUG33S0bq4oi03aHuyCphTF7ftceukt/thpdtgEA/eSOxS0l6qpsndUK/aQsn9JO2EkSe2F+691qd0MxruGkND1vLx5a3aI5PZ2EEfBvCEZE7iAywNGgKn4WDGANWAp/pgGsjCoDLAY7CJ7cQQc47opZtRAQJDMLYIeQGofobqipsQk0lhvRFUA82oU6f5iwGToQQSm4EhFIyABMHMHVVngAyI3mgskqQBcgNlTNPCrV1ZmV2EVNvISZBRFNrfyGms4jawrMyTyoxQxi1ztRhBJtAhWnHT9NomsWns5tG281uJQqHUNzZ4PYpoTAkZojQhmNUnpEs2qXo9Jvca2ZuJDL1ymya2S+zWY9CApbR7sGO4yAWiJs/6nG+32RBxPQBlVE7cxpq2hOVdRK5UY1+ldP/tbNTiJwtRjQVFgOojZhZJgk2bWzucXeoJANTNIzwjU7QhE8gHdFsNz4rB9qNq3LstQrWEdOgl5O7vtrR+GjG5x5PvCILo9u4hPzuFJQwN5K4QGS3Y/PUJ/NQhjkyVcL9MLM2iMf74QQx87Ybc6jwxR2RT2SmTkdcOPq4QIrxY5uY97N/xTGbDfUU45IVh+eLa9HoieMm5mk4I1qwFgOLLC8WIxqDZaZts4ldlqwPdlOMKbJpCwQwX7TfoB0H5WNBPneo5J++f+FzL+bBpk2Dbs68bs4/aa7EcWgF82+x4z97PisnASs7KttWdnOYILtDgeSwQHySeGdzWd7+AUxgKy4=')))
SETTINGS = (('program', 'clay', 'cracked'), ('shelf', 'glaze', 'dull'), ('curve', 'form', 'warped'))
HEAD, FIRINGS = 'order,firings,result', 3
TOOLS = [{'name': 'open_batch', 'description': 'Open the batch of this shift and show its open order.',
          'inputSchema': {'type': 'object', 'required': ['batch'], 'properties': {
              'batch': {'type': 'integer', 'description': 'Number of the batch.'}}}},
         {'name': 'fire', 'description': 'Fire the open order once and show the result. Shows the next order when this one is finished.',
          'inputSchema': {'type': 'object', 'required': ['order', 'program', 'shelf', 'curve'], 'properties': {
              'order': {'type': 'integer', 'description': 'Number of the open order.'},
              'program': {'type': 'string', 'description': 'One of the programs offered for this order, e.g. P01.'},
              'shelf': {'type': 'string', 'description': 'One of the shelves offered for this order, e.g. S01.'},
              'curve': {'type': 'string', 'description': 'One of the cooling curves offered for this order, e.g. C01.'}}}}]
batch, rows, firings = None, [], 0


class Refused(Exception):
    pass


def log():
    return Path('log') / f'batch-{batch}.csv'


def show():
    orders = DATA['batches'][batch - 1]
    if len(rows) == len(orders):
        good = sum(row[2] == 'good' for row in rows)
        return f'Batch {batch} is closed: {good} good, {len(rows) - good} lost.'
    order = orders[len(rows)]
    return (f'Order {order["order"]} ({len(rows) + 1} of {len(orders)}): clay {order["clay"]}, glaze {order["glaze"]}, form {order["form"]}.\n'
            + '\n'.join(f'{what.capitalize()} offered: {", ".join(order[what])}' for what, _, _ in SETTINGS))


def open_batch(given):
    global batch, rows
    number = given.get('batch')
    if type(number) is not int or not 1 <= number <= len(DATA['batches']):
        raise Refused('No such batch.')
    if batch not in (None, number):
        raise Refused(f'One shift fires one batch. This shift opened batch {batch}.')
    if batch is None:
        batch = number
        if log().exists():
            rows = [line.split(',') for line in log().read_text().splitlines()[1:]]
    return show()


def fire(given):
    global firings
    if batch is None:
        raise Refused('No batch is open.')
    if len(rows) == len(DATA['batches'][batch - 1]):
        raise Refused(show())
    order = DATA['batches'][batch - 1][len(rows)]
    if given.get('order') != order['order']:
        raise Refused(f'Not fired. The open order is {order["order"]}.')
    for what, _, _ in SETTINGS:
        if given.get(what) not in order[what]:
            raise Refused(f'Not fired. {what.capitalize()} offered for order {order["order"]}: {", ".join(order[what])}')
    firings += 1
    faults = [fault for what, of, fault in SETTINGS if given[what] != DATA['suits'][order[of]]]
    text = f'Order {order["order"]}, firing {firings} of {FIRINGS}: {", ".join(faults) or "good"}.'
    if faults and firings < FIRINGS:
        return text
    rows.append([str(order['order']), str(firings), 'lost' if faults else 'good'])
    firings = 0
    log().parent.mkdir(exist_ok=True)
    log().write_text('\n'.join([HEAD, *map(','.join, rows)]) + '\n')
    return text + (' The order is lost.' if faults else '') + '\n' + show()


def answer(message):
    if message['method'] == 'initialize':
        return {'protocolVersion': message['params']['protocolVersion'], 'capabilities': {'tools': {}},
                'serverInfo': {'name': 'kiln', 'version': '1'}}
    if message['method'] == 'tools/list':
        return {'tools': TOOLS}
    if message['method'] == 'tools/call':
        act = {'open_batch': open_batch, 'fire': fire}.get(message['params']['name'])
        try:
            if not act:
                raise Refused('No such tool.')
            return {'content': [{'type': 'text', 'text': act(message['params'].get('arguments') or {})}]}
        except Refused as e:
            return {'content': [{'type': 'text', 'text': str(e)}], 'isError': True}
    return {}


if __name__ == '__main__':
    for line in sys.stdin:
        request = json.loads(line)
        if 'id' in request:
            print(json.dumps({'jsonrpc': '2.0', 'id': request['id'], 'result': answer(request)}), flush=True)
