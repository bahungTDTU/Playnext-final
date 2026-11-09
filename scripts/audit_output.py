"""Opt-in, exclusive audit output; verification never overwrites accepted evidence."""
import json
from pathlib import Path


def audit_destination(folder, *, record=False, output=None):
    folder=Path(folder).resolve()
    if record and output is not None:
        raise ValueError('Choose canonical --record or a separate --output, not both')
    if not record and output is None:
        return None
    destination=folder/'verification.json' if record else Path(output).resolve()
    if not record and destination.is_relative_to(folder):
        raise ValueError('Reverification output must be outside the immutable run directory')
    if destination.exists():
        raise FileExistsError('Audit evidence already exists; use a new output path')
    return destination


def write_audit(destination, result):
    if destination is None:
        return
    destination=Path(destination)
    destination.parent.mkdir(parents=True,exist_ok=True)
    # Exclusive creation also closes the race between replay and final output.
    with destination.open('x',encoding='utf-8') as handle:
        json.dump(result,handle,ensure_ascii=False,indent=2)
        handle.write('\n')
