#!/usr/bin/env python3
"""Build the two RU display changes locally from owned Elin references.

FoodInspector is reconstructed from the author's source plus our patch.
Only a new output directory is written; nothing is installed automatically.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def need(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def exact(path, row):
    need(path.is_file() and not path.is_symlink() and path.stat().st_size == row['bytes']
         and sha(path) == row['sha256'], 'Pinned source/reference changed: ' + str(path))


def patch_files(originals, patch):
    lines = patch.splitlines(keepends=True)
    results = {}
    i = 0
    while i < len(lines):
        need(lines[i].startswith('--- '), 'Unexpected patch header')
        old = lines[i][4:].strip(); i += 1
        need(lines[i].startswith('+++ ') and lines[i][4:].strip() == old,
             'Only exact in-place source patches are supported')
        i += 1
        need(old in originals and old not in results, 'Unexpected source in patch')
        source = originals[old].splitlines(keepends=True)
        output = []; cursor = 0
        while i < len(lines) and not lines[i].startswith('--- '):
            match = re.fullmatch(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@.*\n?', lines[i])
            need(match is not None, 'Invalid patch hunk')
            start = int(match.group(1)) - 1
            old_count = int(match.group(2) or 1)
            new_count = int(match.group(4) or 1)
            need(cursor <= start <= len(source), 'Patch hunk order changed')
            output.extend(source[cursor:start]); cursor = start; i += 1
            consumed = produced = 0
            while i < len(lines) and not lines[i].startswith(('@@ ', '--- ')):
                line = lines[i]; i += 1
                need(line and line[0] in ' +-','Unsupported patch line')
                if line[0] in ' -':
                    need(cursor < len(source) and source[cursor] == line[1:],
                         'Patch source context differs')
                    cursor += 1; consumed += 1
                if line[0] in ' +':
                    output.append(line[1:]); produced += 1
            need(consumed == old_count and produced == new_count, 'Patch hunk size mismatch')
        output.extend(source[cursor:]); results[old] = ''.join(output)
    need(set(results) == set(originals), 'Patch omits an expected source file')
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--elin-directory', required=True)
    parser.add_argument('--workshop-content', required=True,
                        help='Steam steamapps/workshop/content, containing 2135150/3382730130')
    parser.add_argument('--output', required=True, help='New, nonexistent directory')
    parser.add_argument('--prepare-only', action='store_true', help='Verify inputs and prepare source, without compilation')
    parser.add_argument('--csc', default='C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe')
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    manifest = json.loads((repo / 'translations/build-inputs.json').read_text(encoding='utf-8'))
    game = Path(args.elin_directory).expanduser().resolve(strict=True)
    food = Path(args.workshop_content).expanduser().resolve(strict=True) / '2135150/3382730130'
    references = []
    for row in manifest['references']:
        path = game / row['path']; exact(path, row); references.append(path)
    originals = {}
    for name, row in manifest['foodinspector_sources'].items():
        path = food / name; exact(path, row)
        originals[name] = path.read_text(encoding='utf-8-sig')
    patch = repo / 'translations/foodinspector-ru1.patch'
    exact(patch, manifest['patch'])
    results = patch_files(originals, patch.read_text(encoding='utf-8'))
    sell = repo / 'translations/SellPrice.cs'; exact(sell, manifest['sellprice_source'])
    for original, content in results.items():
        expected = manifest['patched_sources'][original]
        data = content.encode('utf-8')
        need(len(data) == expected['bytes'] and hashlib.sha256(data).hexdigest() == expected['sha256'],
             'Patched source digest differs')
    output = Path(args.output).expanduser().absolute()
    need(output.parent.resolve(strict=True) == output.parent and not os.path.lexists(output),
         'Use a new directory under a canonical existing parent')
    need(not output.is_relative_to(game) and not output.is_relative_to(food)
         and not output.is_relative_to(repo), 'Output must be outside source inputs')
    if not args.prepare_only:
        csc = Path(args.csc).expanduser().resolve(strict=True)
        need(csc.is_file(), 'C# compiler missing')
    output.mkdir()
    sources = output / 'source'; sources.mkdir()
    (sources / 'SellPrice.cs').write_bytes(sell.read_bytes())
    for name, content in results.items():
        (sources / ('FoodInspector.' + Path(name).name)).write_bytes(content.encode('utf-8'))
    receipt = {'schema': 1, 'revision': 'Vanilla+ Elin RU1', 'status': 'SOURCE_PREPARED',
               'game_modified': False, 'references_sha256': sha(repo / 'translations/build-inputs.json')}
    if not args.prepare_only:
        common = [str(csc), '/nologo', '/noconfig', '/nostdlib+', '/target:library',
                  '/platform:anycpu', '/optimize+', '/langversion:5', '/utf8output',
                  '/codepage:65001'] + ['/reference:' + str(p) for p in references]
        builds = [('SellPrice.dll', ['SellPrice.cs']),
                  ('flammpfeil.FoodInspector.dll', ['FoodInspector.EntryPoint.cs', 'FoodInspector.Patch.cs'])]
        receipt['outputs'] = []
        for dll, source_names in builds:
            cmd = common + ['/out:' + str(output / dll)] + [str(sources / n) for n in source_names]
            done = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
            (output / (dll + '.compile.log')).write_bytes(done.stdout + done.stderr)
            need(done.returncode == 0, 'C# compilation failed; inspect the local compile log')
            result = output / dll
            need(result.is_file() and result.read_bytes()[:2] == b'MZ', 'Compiler output missing')
            receipt['outputs'].append({'path': dll, 'bytes': result.stat().st_size, 'sha256': sha(result)})
        receipt['status'] = 'COMPILED_LOCALLY_NOT_INSTALLED'
    (output / 'build-receipt.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as error:
        print('STOP: ' + str(error), file=sys.stderr)
        sys.exit(1)
