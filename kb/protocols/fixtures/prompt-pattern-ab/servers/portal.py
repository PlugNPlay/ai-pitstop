"""MCP server of a supplier portal with one tool (stdio, stdlib only): one call returns the delivery note of one supplier."""
import base64, json, sys, zlib

NOTES = json.loads(zlib.decompress(base64.b64decode('eNptkstugzAQRX9lxBpZYB6hdFf1te626sKBSUA4dmpMUFT13ztOgFDICuF53DN35sd7qk3TCym9HD4DH7xnlPUJzRmUtghjNAeLAqzuUfoQBlAIY7VqQe8g5D5EjN5QFNUj6BMq2Ev6+BAv81K2SYY8cTRaUWUKxxoLbKktZ8m1C/O+HEmnDmjQgfEV2BDMSUGVEpdQPKYXlo1iUiiLxskFN7mYPYzQB2GL6vIYzrskZEjAOJ9BvbTNTpvyvltDMIet7smnbDl+wuJR8SiFxaWey4lZNlF1e7JsnRAkM6BX2o7ut2dHlDqkD/zusLUwBqCQusXSJ0Qo57jX+jeDqtLS3p9ojOaX363WzcppKuIsneZCVdQ0++Yfdhw7I6NoSNppWaKhTslsHYzPl/8ujNF9XTSOK1xxTWHympbboF1cW0pU2W3BRddWtbu3fzvJ3DC3JFtRT7qRRZ+IHJ/Qfv8Am/L7Og==')))
TOOLS = [{'name': 'delivery_note', 'description': 'Get the delivery note of one supplier for today.',
          'inputSchema': {'type': 'object', 'required': ['supplier'], 'properties': {
              'supplier': {'type': 'string', 'enum': list(NOTES), 'description': 'Name of the supplier.'}}}}]
calls = dict.fromkeys(NOTES, 0)


def answer(message):
    if message['method'] == 'initialize':
        return {'protocolVersion': message['params']['protocolVersion'], 'capabilities': {'tools': {}},
                'serverInfo': {'name': 'portal', 'version': '1'}}
    if message['method'] == 'tools/list':
        return {'tools': TOOLS}
    if message['method'] == 'tools/call':
        supplier = (message['params'].get('arguments') or {}).get('supplier')
        if supplier not in NOTES:
            return {'content': [{'type': 'text', 'text': 'No such supplier. Known: ' + ', '.join(NOTES)}], 'isError': True}
        queue, note = NOTES[supplier]
        calls[supplier] += 1
        text = note if calls[supplier] > queue else f'{supplier}: still busy, try again later.'
        return {'content': [{'type': 'text', 'text': text}]}
    return {}


if __name__ == '__main__':
    for line in sys.stdin:
        request = json.loads(line)
        if 'id' in request:
            print(json.dumps({'jsonrpc': '2.0', 'id': request['id'], 'result': answer(request)}), flush=True)
