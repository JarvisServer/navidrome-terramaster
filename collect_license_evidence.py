#!/usr/bin/env python3
"""Collect factual evidence. This does not certify license compliance.

Run after audit_licenses.py on the Linux audit host. It never uses credentials.
"""
import hashlib, json, pathlib, subprocess, tarfile, zipfile

R = pathlib.Path(__file__).resolve().parent
L = R / 'license-materials'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def stream(path):
    decoder = json.JSONDecoder(); text = path.read_text(); out = []
    while text.strip():
        text = text.lstrip(); obj, end = decoder.raw_decode(text)
        out.append(obj); text = text[end:]
    return out

go = json.loads((L / 'GO-DEPENDENCIES.json').read_text())
npm = json.loads((L / 'NPM-DEPENDENCIES.json').read_text())
archive = R / 'downloads/navidrome_0.65.0_linux_amd64.tar.gz'
binary = R / 'build/package/usr/local/hermes-navidrome/bin/navidrome'
with tarfile.open(archive) as tf:
    original_hash = hashlib.sha256(tf.extractfile('navidrome').read()).hexdigest()
assert original_hash == digest(binary), 'Candidate binary differs from official archive'
deb = R / 'dist/hermes-navidrome_x86_64.deb'
assert digest(deb) == '41f34b7f20133aea43a03553bf62825ecba044b59f209598375a723d1e352963'
plugin = R / 'downloads/apple-music.ndp'
with zipfile.ZipFile(plugin) as z:
    plugin_manifest = json.loads(z.read('manifest.json'))

source_cache = []
modules = {}
for filename in ('navidrome-go-modules.json', 'plugin-go-modules.json'):
    for m in stream(R / 'audit' / filename):
        modules[(m['Path'], m['Version'])] = m
        source_cache.append({'module': m['Path'], 'version': m['Version'],
                             'sum': m.get('Sum'), 'zip_sha256': digest(pathlib.Path(m['Zip']))})

buildinfo = subprocess.check_output(['go', 'version', '-m', str(binary)], text=True)
lines = buildinfo.splitlines()
verified_sums = []
for i, line in enumerate(lines):
    fields = line.strip().split()
    if not fields or fields[0] != 'dep':
        continue
    if i + 1 < len(lines) and lines[i + 1].strip().startswith('=>'):
        fields = lines[i + 1].strip().split()
    name, version, checksum = fields[1:4]
    assert modules[(name, version)]['Sum'] == checksum, (name, version, 'sum mismatch')
    verified_sums.append({'path': name, 'version': version, 'sum': checksum})
assert len(verified_sums) == 100
(L / 'UPSTREAM-BINARY-BUILDINFO.txt').write_text(buildinfo.replace(str(binary), 'navidrome', 1))

evidence = {
    'audit_date': '2026-12-06', 'decision': 'BLOCKED',
    'scope': 'Candidate 0.65.0.1 only; technical license/source review, not a legal certification',
    'package_sha256': digest(deb), 'binary_sha256': digest(binary),
    'binary_identical_to_official_archive': True,
    'upstream_commit': 'b2debbb31c4c75cfede0c9f757c1abd03de476d4',
    'plugin_sha256': digest(plugin), 'plugin_manifest': plugin_manifest,
    'go_modules_fetched': len(go),
    'go_modules_linked_in_binary': sum(x['linked_in_upstream_binary'] for x in go),
    'go_linked_modules_with_verified_source_checksums': verified_sums,
    'linked_go_modules_without_notice_file': [x for x in go if x['linked_in_upstream_binary'] and not x['notices']],
    'npm_packages_installed': len(npm),
    'npm_packages_not_marked_dev': sum(not x['dev'] for x in npm),
    'npm_missing_notice_file': [x for x in npm if not x['notices']],
    'npm_runtime_caveat': 'Lockfile dev flags are not a list of modules actually shipped in the minified UI. Some notices may exist in source headers, README files or bundled JavaScript; absence of a LICENSE file alone does not establish infringement.',
    'candidate_license_directory_files': sorted(str(p.relative_to(binary.parent.parent / 'licenses')) for p in (binary.parent.parent / 'licenses').rglob('*') if p.is_file()),
    'font_evidence': json.loads((R / 'FONT-AUDIT.json').read_text()),
    'compiler_comment': subprocess.check_output(['readelf', '-p', '.comment', str(binary)], text=True),
    'source_cache_evidence': source_cache,
    'blockers': [
        'No complete mapping of the distributed binary/UI/plugin to all required third-party notices and copyright statements.',
        'Published top-level source archives do not include the full source/dependency closure; embedded and generated components need explicit preferred sources and build/relink instructions.',
        'Static glibc/compiler-runtime provenance and the applicable source/relink compliance route have not been established for the upstream standalone binary.'
    ],
    'release_gate': 'No TerraMaster version submission and no re-publication of an installable candidate until all blockers are resolved.'
}
(R / 'LICENSE-AUDIT.json').write_text(json.dumps(evidence, indent=2) + '\n')
(L / 'README.txt').write_text('License review evidence for Hermes Navidrome 0.65.0.1, 2026-12-06.\nStatus: BLOCKED. This collection is incomplete and is not a certified Corresponding Source bundle.\nSee LICENSE-AUDIT.md and LICENSE-AUDIT.json. All copied upstream notices retain their original terms.\n')
print(json.dumps({k: evidence[k] for k in ('decision', 'package_sha256', 'binary_identical_to_official_archive', 'go_modules_fetched', 'go_modules_linked_in_binary', 'npm_packages_installed', 'npm_packages_not_marked_dev')}, indent=2))
