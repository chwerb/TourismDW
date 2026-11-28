"""Check strict UTF-8 decoding and flag possible mojibake for manual review."""
import argparse
import codecs
from pathlib import Path


def audit(path):
    raw = Path(path).read_bytes()
    try:
        text = raw.decode('utf-8-sig', errors='strict')
    except UnicodeDecodeError as exc:
        return {'valid_utf8': False, 'error_byte': exc.start,
                'note': 'Original encoding must be identified before conversion.'}
    patterns = ('Ã', 'Â', 'â€', '\ufffd')
    return {'valid_utf8': True, 'utf8_bom': raw.startswith(codecs.BOM_UTF8),
            'possible_mojibake_markers': {p: text.count(p) for p in patterns},
            'note': 'Markers are heuristic; legitimate characters may be flagged.'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('files', nargs='+')
    for filename in p.parse_args().files:
        print(filename, audit(filename))
