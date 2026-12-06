#!/usr/bin/env python3
import json,pathlib,urllib.request,urllib.error,re
R=pathlib.Path(__file__).resolve().parent;L=R/'license-materials'
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'Hermes-License-Audit'})
    return urllib.request.urlopen(req,timeout=60).read()
records=json.loads((L/'NPM-DEPENDENCIES.json').read_text())
unresolved=[]
for p in records:
    if p['notices']:continue
    name=p['name'];ver=p['version']
    data=json.loads(get('https://registry.npmjs.org/'+name+'/'+ver))
    repo=data.get('repository',{});repo=repo.get('url','') if isinstance(repo,dict) else repo
    match=re.search(r'github.com[:/]([^/]+/[^/#]+)',repo)
    head=data.get('gitHead'); found=[]
    if match and head:
        full=match[1].removesuffix('.git')
        for filename in ['LICENSE','LICENSE.md','LICENSE.txt','LICENSE-MIT','license','license.md','license.txt','License.txt','LICENCE','LICENCE.md','COPYING']:
            try: content=get(f'https://raw.githubusercontent.com/{full}/{head}/{filename}')
            except urllib.error.HTTPError as e:
                if e.code==404:continue
                raise
            target=L/'npm'/(name+'@'+ver)/('UPSTREAM-'+filename)
            target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(content)
            found.append(str(target.relative_to(L)));p['notice_source']=f'https://github.com/{full}/blob/{head}/{filename}'
            break
    p['notices']=found;p['source_git_commit']=head;p['source_repository']=repo
    if not found:unresolved.append((name,ver,repo,head))
(L/'NPM-DEPENDENCIES.json').write_text(json.dumps(records,indent=2)+'\n')
print('Still missing:',json.dumps(unresolved,indent=2))
