#!/usr/bin/env python3
"""Build the independent Hermes TOS 7 package. Run on Linux with dpkg-deb."""
import hashlib, io, json, os, pathlib, shutil, subprocess, tarfile, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
APP = 'hermes-navidrome'
VERSION = '0.65.0.1'
UPSTREAM = '0.65.0'
BASE = f'/usr/local/{APP}'
DIST = ROOT / 'dist'
STAGE = ROOT / 'build' / 'package'
CACHE = ROOT / 'downloads'
for p in (DIST, CACHE): p.mkdir(exist_ok=True)
if STAGE.exists(): shutil.rmtree(STAGE)
STAGE.mkdir(parents=True)

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent':'Hermes-Navidrome-Packager'})
    return urllib.request.urlopen(req, timeout=120).read()

def write(path, value, mode=0o644):
    p = STAGE / path.lstrip('/')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(value, encoding='utf-8', newline='\n')
    p.chmod(mode)
    return p

release = json.loads(get(f'https://api.github.com/repos/navidrome/navidrome/releases/tags/v{UPSTREAM}'))
asset = next(a for a in release['assets'] if a['name']==f'navidrome_{UPSTREAM}_linux_amd64.tar.gz')
archive = CACHE / asset['name']
if not archive.exists(): archive.write_bytes(get(asset['browser_download_url']))
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
assert asset['digest'] == 'sha256:'+digest, 'Upstream archive digest mismatch'
with tarfile.open(archive) as tf:
    for member in ('navidrome', 'LICENSE', 'README.md'):
        content = tf.extractfile(member).read()
        p = STAGE / BASE.lstrip('/') / ('bin/navidrome' if member=='navidrome' else 'licenses/'+member)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content)
        p.chmod(0o755 if member=='navidrome' else 0o644)

config = dict(id=APP, icon=f'/images/icons/{APP}.svg', publisher='Hermes', exec=True,
              open_path=True, path=f'/{APP}/', help='https://www.navidrome.org/docs/',
              version=VERSION, recommend=False, beta=True, low_version='7.0',
              category=['Audio_Video_Entertainment'], depend=[], relation=[],
              platform='x86_64', official='https://www.navidrome.org',
              application_type='deb', system_id=APP, package=APP, user=APP,
              all_user_display=True, allow_open_in_mobile=True)
write(BASE+'/config.ini', json.dumps(config, indent=2)+'\n')
write(BASE+f'/images/icons/{APP}.svg', '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128"><rect width="128" height="128" rx="28" fill="#125980"/><path d="M53 29v58a14 14 0 1 1-9-13V39l53-12v49a14 14 0 1 1-9-13V39Z" fill="#fff"/></svg>\n''')

descriptions = {
 'en-us': 'Independent Hermes package of Navidrome, the open source music server. Stream your own music through a browser or Subsonic clients. Includes a dedicated service user, persistent data and FFmpeg transcoding.',
 'it-it': 'Pacchetto indipendente Hermes di Navidrome, server musicale open source. Ascolta la tua musica dal browser o con client Subsonic. Include utente di servizio dedicato, dati persistenti e transcodifica FFmpeg.'}
lang=''
for code in ['zh-cn','zh-hk','en-us','fr-fr','de-de','it-it','es-es','hu-hu','ja-jp','ko-kr','pl-pl','ru-ru','tr-tr','pt-pt']:
    lang += f'[{code}]\nname = "Navidrome (Hermes)"\nauth = "Hermes"\ndescript = "{descriptions.get(code,descriptions["en-us"])}"\nrelease_note = "Initial TOS 7 beta package. Navidrome 0.65.0."\nimportant = "Independent community package. Uses port 14533. Put music in hermes-navidrome-data/music. The original OutkastM package is not migrated automatically. Read the README before installing."\n\n'
write(BASE+f'/{APP}.lang',lang)
write(BASE+'/config/navidrome.toml', f'''Address = "0.0.0.0"
Port = 14533
BaseUrl = "/{APP}/app"
DataFolder = "{BASE}/data/persistent/state"
CacheFolder = "{BASE}/data/cache"
MusicFolder = "{BASE}/data/persistent/music"
FFmpegPath = "/usr/bin/ffmpeg"
Scanner.Schedule = "@every 24h"
LogLevel = "info"
TranscodingCacheSize = "150MiB"
EnableExternalServices = false
Agents = "apple-music"
''')
plugin_url='https://github.com/navidrome/apple-music-plugin/releases/download/v0.2.0/apple-music.ndp'
plugin_sha='3682751e72caa5cc46b3f7ab70de70ea026f0a38a47f780b2d2b4922ed0ad154'
plugin=CACHE/'apple-music.ndp'
if not plugin.exists(): plugin.write_bytes(get(plugin_url))
assert hashlib.sha256(plugin.read_bytes()).hexdigest()==plugin_sha
(STAGE/BASE.lstrip('/')/'plugins-available').mkdir()
shutil.copyfile(plugin,STAGE/BASE.lstrip('/')/'plugins-available/apple-music.ndp')
plugin_license=get('https://raw.githubusercontent.com/navidrome/apple-music-plugin/v0.2.0/LICENSE').decode()
write(BASE+'/licenses/APPLE-MUSIC-LICENSE',plugin_license)
write(BASE+'/bin/enable-apple-music',f'''#!/bin/bash
set -e
[ "$(id -u)" = 0 ] || {{ echo "Run as NAS administrator" >&2; exit 1; }}
base={BASE}
state="$base/data/persistent/state"
[ -f "$state/navidrome.db" ] || {{ echo "Start Navidrome once first" >&2; exit 1; }}
systemctl stop {APP}.service
trap 'systemctl start {APP}.service' EXIT
install -d -m 750 -o {APP} -g {APP} "$state/plugins"
install -m 640 -o {APP} -g {APP} "$base/plugins-available/apple-music.ndp" "$state/plugins/apple-music.ndp"
cli() {{ runuser -u {APP} -- "$base/bin/navidrome" --datafolder "$state" --configfile "$base/config/navidrome.toml" "$@"; }}
cli plugin rescan
cli plugin edit apple-music --all-libraries --all-users --no-write-access --config '{{"countries":"it,us","cache_ttl_days":7,"enable_album_images":true,"enable_album_info":false,"enable_artist_url":false,"enable_artist_biography":false,"enable_artist_images":false,"enable_similar_artists":false,"enable_top_songs":false}}'
cli plugin enable apple-music
cp -p "$base/config/navidrome.toml" "$state/navidrome.before-apple-music.toml"
chown {APP}:{APP} "$state/navidrome.before-apple-music.toml"
sed -i 's/^EnableExternalServices = false$/EnableExternalServices = true/' "$base/config/navidrome.toml"
cli artwork reprocess --kind al --source absent --yes
echo "Apple Music album artwork enabled; album and artist names are sent to Apple."
''',0o755)
write(BASE+f'/init.d/{APP}.service', f'''[Unit]
Description=Navidrome music server (Hermes)
After=network.target
StartLimitBurst=5
StartLimitIntervalSec=60
[Service]
Type=simple
User={APP}
Group={APP}
WorkingDirectory={BASE}
ExecStart={BASE}/bin/navidrome --configfile {BASE}/config/navidrome.toml
Restart=on-failure
RestartSec=10
TimeoutStartSec=30
TimeoutStopSec=10
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
PrivateTmp=true
ReadWritePaths={BASE}/data/cache {BASE}/data/persistent/state {BASE}/logs
ReadOnlyPaths={BASE}/data/persistent/music
LimitNOFILE=65536
CPUQuota=200%
MemoryMax=2048M
[Install]
WantedBy=multi-user.target
''')
write(BASE+f'/nginx/{APP}.conf', f'''location /{APP}/app/ {{
    proxy_pass http://127.0.0.1:14533;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_buffering off;
    proxy_read_timeout 3600;
}}
location /{APP}/ {{
    alias {BASE}/webui/;
    index index.html;
}}
''')
html = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Navidrome (Hermes)</title><h1>Navidrome</h1><p>Independent Hermes package for TerraMaster.</p><p><a href="./app/">Open music library / Apri libreria musicale</a></p><p>Place music in the hermes-navidrome-data/music shared folder. Create your administrator account on first opening.</p><p>The data folder is retained after uninstall. Online metadata is disabled by default; enable external services only if you want to send artist and album names to metadata providers.</p></html>'''
buf=io.BytesIO()
with tarfile.open(fileobj=buf,mode='w:bz2') as tf:
    b=html.encode(); info=tarfile.TarInfo('webui/index.html'); info.size=len(b); info.mode=0o644; tf.addfile(info,io.BytesIO(b))
(STAGE/BASE.lstrip('/')/'webui.bz2').write_bytes(buf.getvalue())
write('DEBIAN/control',f'''Package: {APP}
Version: {VERSION}
Architecture: amd64
Section: sound
Priority: optional
Maintainer: Hermes <356770483+JarvisServer@users.noreply.github.com>
Depends: systemd, ffmpeg, bzip2
Homepage: https://www.navidrome.org
Description: Navidrome music server for TerraMaster TOS 7 (Hermes)
 Independent community packaging of the unmodified upstream Navidrome binary.
 Persistent library state, dedicated runtime user and FFmpeg transcoding.
''')
write('DEBIAN/conffiles',BASE+'/config/navidrome.toml\n')
write('DEBIAN/preinst',f'''#!/bin/bash
set -e
if [ "$1" = upgrade ]; then
    systemctl stop {APP}.service
fi
exit 0
''',0o755)
write('DEBIAN/postinst',f'''#!/bin/bash
set -e
[ "$1" = configure ] || exit 0
base={BASE}
id -u {APP} >/dev/null
# TOS creates the non-root user and maps the application onto its chosen volume.
physical=$(readlink -f "$base")
case "$physical" in
    /Volume[0-9]*/@apps/{APP}) volume=${{physical%%/@apps/*}} ;;
    *) echo "Expected a TOS application volume; refusing system-disk data storage" >&2; exit 1 ;;
esac
share="$volume/{APP}-data"
if [ ! -d "$share" ]; then
    ter_share_add -device "${{volume#/}}" -name {APP}-data -owner {APP}
fi
[ -d "$share" ] || exit 1
install -d -m 750 -o {APP} -g {APP} "$share/state" "$share/music" "$base/data/cache" "$base/logs"
if [ -L "$base/data/persistent" ]; then
    [ "$(readlink -f "$base/data/persistent")" = "$share" ] || exit 1
elif [ -e "$base/data/persistent" ]; then
    echo "Existing data path requires manual review" >&2; exit 1
else
    ln -s "$share" "$base/data/persistent"
fi
tar -xjf "$base/webui.bz2" -C "$base"
systemctl daemon-reload
systemctl enable {APP}.service
systemctl start {APP}.service
exit 0
''',0o755)
write('DEBIAN/prerm',f'''#!/bin/bash
set -e
case "$1" in
    remove|upgrade|deconfigure) systemctl stop {APP}.service ;;
esac
if [ "$1" = remove ]; then systemctl disable {APP}.service; fi
exit 0
''',0o755)
write('DEBIAN/postrm','''#!/bin/bash
set -e
# TOS owns user/service registration. Preserve the shared folder and database.
systemctl daemon-reload
exit 0
''',0o755)
for d in ['data','logs']:
    (STAGE/BASE.lstrip('/')/d).mkdir(exist_ok=True)

provenance = dict(upstream_version=UPSTREAM,upstream_tag='v'+UPSTREAM,release_url=release['html_url'],
                  asset_url=asset['browser_download_url'],sha256=digest,packaging_version=VERSION,
                  publisher='Hermes', source_url=f'https://github.com/navidrome/navidrome/tree/v{UPSTREAM}',
                  build_instructions='https://www.navidrome.org/docs/installation/build-from-source/')
write(BASE+'/licenses/PROVENANCE.json',json.dumps(provenance,indent=2)+'\n')
out=DIST/f'{APP}_x86_64.deb'
subprocess.run(['dpkg-deb','--root-owner-group','-Zxz','--build',str(STAGE),str(out)],check=True)
(DIST/(out.name+'.sha256')).write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'  '+out.name+'\n')
(DIST/'PROVENANCE.json').write_text(json.dumps(provenance,indent=2)+'\n')
# Corresponding upstream source is supplied as a separate release asset.
src=DIST/f'navidrome-{UPSTREAM}-source.tar.gz'
if not src.exists(): src.write_bytes(get(f'https://codeload.github.com/navidrome/navidrome/tar.gz/refs/tags/v{UPSTREAM}'))
(DIST/(src.name+'.sha256')).write_text(hashlib.sha256(src.read_bytes()).hexdigest()+'  '+src.name+'\n')
psrc=DIST/'apple-music-plugin-0.2.0-source.tar.gz'
if not psrc.exists(): psrc.write_bytes(get('https://codeload.github.com/navidrome/apple-music-plugin/tar.gz/refs/tags/v0.2.0'))
(DIST/(psrc.name+'.sha256')).write_text(hashlib.sha256(psrc.read_bytes()).hexdigest()+'  '+psrc.name+'\n')
print(out)
