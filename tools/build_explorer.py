"""Build the offline browser catalog from the case manifest and archived Python files."""
import argparse
import ast
import json
from pathlib import Path


def package(media):
    root = media/'cvi-explorer'
    case_data = json.loads((root/'cases.json').read_text())
    examples = case_data['examples']
    programs = {}
    ids, gallery = set(), set()
    def asset(rel):
        p = (root/rel).resolve()
        if not p.is_relative_to(media.resolve()) or not p.is_file():
            raise ValueError(f'Invalid media path {rel}')
        return p
    for case in examples:
        if case['id'] in ids or not case['variants']:
            raise ValueError('Expected unique cases with at least one variant')
        ids.add(case['id'])
        if 'galleryIndex' in case and case['galleryIndex'] is not None:
            index = case['galleryIndex']
            if index in gallery: raise ValueError(f'Duplicate gallery item {index}')
            gallery.add(index)
        for key in ('input','nextInput'):
            if case.get(key): asset(case[key])
        for variant in case['variants']:
            asset(variant['image'])
            path = asset(variant['code'])
            source = path.read_text()
            ast.parse(source)
            programs[variant['code']] = source
    catalog = dict(examples=examples, programs=programs)
    body = json.dumps(catalog, ensure_ascii=False, separators=(',',':'))
    (root/'catalog.js').write_text('window.cviExplorer = ' + body + ';\n')
    print(f'{len(ids)} cases, {len(programs)} unique programs, {len(gallery)} gallery links.')

if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--media', type=Path, default=Path(__file__).resolve().parents[1]/'media')
    package(cli.parse_args().media)
