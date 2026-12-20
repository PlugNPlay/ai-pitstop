"""Shared rule for protocol_rev: sha256 over the protocol file plus every script it lists as '- kb/tools/<file>',
first 12 hex chars. None if the protocol or a listed script is missing. Stdlib only. Used by report scripts and the checker."""
import os, re, hashlib
def protocol_rev(kb_dir, protocol_id):
    pf = os.path.join(kb_dir, 'protocols', protocol_id + '.md')
    if not os.path.exists(pf): return None
    h = hashlib.sha256(); txt = open(pf, 'rb').read(); h.update(txt)
    for rel in re.findall(r'^- (kb/tools/\S+)', txt.decode('utf-8', 'replace'), re.M):
        fp = os.path.join(os.path.dirname(os.path.abspath(kb_dir)), rel)
        if not os.path.exists(fp): return None
        h.update(open(fp, 'rb').read())
    return h.hexdigest()[:12]
