#!/usr/bin/env python3
"""Inventory the actual release dependencies and retain their license notices."""
import collections, hashlib, json, pathlib, re, shutil, subprocess
R=pathlib.Path(__file__).resolve().parent
A=R/'audit'; O=R/'license-materials'; O.mkdir(exist_ok=True)
decoder=json.JSONDecoder()
def stream(path):
    t=path.read_text(); out=[]
    while t.strip():
        t=t.lstrip(); obj,n=decoder.raw_decode(t);out.append(obj);t=t[n:]
    return out
modules={}
for path in ['navidrome-go-modules.json','plugin-go-modules.json']:
    for m in stream(A/path):
        assert not m.get('Error'),m
        modules[(m['Path'],m['Version'])]=m
buildinfo=subprocess.check_output(['go','version','-m',str(R/'build/package/usr/local/hermes-navidrome/bin/navidrome')],text=True)
(O/'UPSTREAM-BINARY-BUILDINFO.txt').write_text(buildinfo)
linked=[]
lines=buildinfo.splitlines()
for i,line in enumerate(lines):
    fields=line.strip().split('\t')
    if fields[0]!='dep':continue
    name,ver=fields[1:3]
    if i+1<len(lines) and lines[i+1].strip().startswith('=>\t'):
        name,ver=lines[i+1].strip().split('\t')[1:3]
    assert (name,ver) in modules,(name,ver)
    linked.append((name,ver))
notice=re.compile(r'^(licen[cs]e|copying|copyright|notice|authors|patents)([._-].*)?$',re.I)
def proxy_escape(value):
    # Go module proxy encodes uppercase letters as ! followed by lowercase.
    return ''.join('!'+c.lower() if c.isupper() else c for c in value)

records=[]
for key,m in sorted(modules.items()):
    name,ver=key; d=pathlib.Path(m['Dir']); found=[]
    for f in d.rglob('*'):
        if f.is_file() and notice.match(f.name):
            rel=f.relative_to(d)
            if any(x in ('testdata','vendor','.git','node_modules') for x in rel.parts):continue
            target=O/'go'/(name+'@'+ver)/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,target)
            found.append(str(target.relative_to(O)))
    records.append(dict(path=name,version=ver,sum=m.get('Sum'),linked_in_upstream_binary=key in linked,notices=found,source='https://proxy.golang.org/'+proxy_escape(name)+'/@v/'+proxy_escape(ver)+'.zip'))
(O/'GO-DEPENDENCIES.json').write_text(json.dumps(records,indent=2)+'\n')
lock=json.loads((A/'navidrome-0.65.0/ui/package-lock.json').read_text())
nodes=A/'navidrome-0.65.0/ui'
npm=[]
for rel,p in lock['packages'].items():
    if not rel or not (nodes/rel/'package.json').exists():continue
    package=json.loads((nodes/rel/'package.json').read_text());name=package['name'];ver=package['version'];found=[]
    d=nodes/rel
    for f in d.rglob('*'):
        if not f.is_file() or not notice.match(f.name):continue
        relative=f.relative_to(d)
        if 'node_modules' in relative.parts:continue
        target=O/'npm'/(name+'@'+ver)/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,target);found.append(str(target.relative_to(O)))
    npm.append(dict(name=name,version=ver,dev=p.get('dev',False),license=p.get('license',package.get('license')),resolved=p.get('resolved'),integrity=p.get('integrity'),notices=found))
(O/'NPM-DEPENDENCIES.json').write_text(json.dumps(npm,indent=2)+'\n')
print('Go modules:',len(records),'linked:',len(linked),'linked missing notices:',[(x['path'],x['version']) for x in records if x['linked_in_upstream_binary'] and not x['notices']])
print('NPM packages:',len(npm),'production:',sum(not x['dev'] for x in npm))
print('Production NPM license declarations:',collections.Counter(str(x['license']) for x in npm if not x['dev']))
print('Production NPM missing notices:',[(x['name'],x['version'],x['license']) for x in npm if not x['dev'] and not x['notices']])
print('Go LGPL/copyleft candidates:')
for x in records:
    if not x['linked_in_upstream_binary']:continue
    for n in x['notices']:
        t=(O/n).read_text(errors='replace')
        if any(s in t for s in ['LESSER GENERAL PUBLIC LICENSE','Mozilla Public License','Affero']):print(x['path'],n);break
