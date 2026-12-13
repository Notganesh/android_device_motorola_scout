#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Exercise the actual Lineage extract-utils chain on a private copy."""
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path

from extract_utils.file import File
from extract_utils.fixups_blob import BlobFixupCtx

folder = Path(__file__).resolve().parent
device = folder.parents[1]
name = 'vendor/lib64/libcodec2_soft_ddpdec.so'
fixups = runpy.run_path(str(device / 'extract-files.py'))['blob_fixups']
ctx = BlobFixupCtx(str(device))
with tempfile.TemporaryDirectory() as work:
    path = Path(work) / 'decoder.so'
    path.write_bytes(Path(sys.argv[1]).read_bytes())
    fixups[name].run(ctx, File(name), str(path))
    first = path.read_bytes()
    fixups[name].run(ctx, File(name), str(path))
    assert path.read_bytes() == first
    asm = folder / 'qmf-args.S'
    subprocess.run(['aarch64-linux-android35-clang', '-c', str(asm), '-o', 'args.o'],
                   cwd=work, check=True)
    subprocess.run(['llvm-objcopy', '-O', 'binary', '--only-section=.text',
                    'args.o', 'args.bin'], cwd=work, check=True)
    assert (Path(work) / 'args.bin').read_bytes() == first[0x1c2210:0x1c223c]
    bad = first[:-1] + bytes([first[-1] ^ 1])
    path.write_bytes(bad)
    try:
        fixups[name].run(ctx, File(name), str(path))
    except ValueError as exc:
        assert 'Unexpected Scout DD+' in str(exc)
    else:
        raise AssertionError('Accepted a different library')
    assert path.read_bytes() == bad
    if len(sys.argv) == 3:
        with open(sys.argv[2], 'xb') as out:
            out.write(first)
    print('PASS: extraction, repeated extraction, assembly and digest guard')
