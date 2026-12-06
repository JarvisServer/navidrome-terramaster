#!/bin/bash
set -euo pipefail
id=hermes-navidrome
base=/usr/local/$id
physical=/Volume1/@apps/$id
mkdir -p "$physical" /test-shims
ln -s "$physical" "$base"
dpkg-deb -x /artifacts/${id}_x86_64.deb /tmp/extracted
cp -a /tmp/extracted/usr/local/$id/. "$physical/"
dpkg-deb -e /artifacts/${id}_x86_64.deb /tmp/control
# Simulate only platform registration. Never claim this tests TOS App Center.
cat >/test-shims/ter_share_add <<'SH'
#!/bin/bash
set -e
mkdir -p /Volume1/hermes-navidrome-data
chown hermes-navidrome:hermes-navidrome /Volume1/hermes-navidrome-data
chmod 750 /Volume1/hermes-navidrome-data
SH
cat >/test-shims/systemctl <<'SH'
#!/bin/bash
printf '%s\n' "$*" >> /tmp/systemctl-calls
SH
chmod 755 /test-shims/*
export PATH=/test-shims:$PATH
for script in preinst postinst prerm postrm; do bash -n /tmp/control/$script; done
/tmp/control/preinst install
/tmp/control/postinst configure
python3 - <<'PY'
import json, pathlib, configparser, tarfile
b=pathlib.Path('/usr/local/hermes-navidrome')
c=json.loads((b/'config.ini').read_text())
assert c['id']==c['package']==c['system_id']==c['user']=='hermes-navidrome'
assert c['beta'] and c['open_path'] and c['path']=='/hermes-navidrome/'
assert c['low_version']=='7.0' and c['platform']=='x86_64'
lang=configparser.ConfigParser(); lang.read(b/'hermes-navidrome.lang')
assert len(lang.sections())==14
for s in lang.sections():
    assert all(lang[s][k].strip('"') for k in ('name','auth','descript'))
assert not (b/'hermes-navidrome.lang').read_bytes().startswith(b'\xef\xbb\xbf')
assert '\r' not in (b/'hermes-navidrome.lang').read_text()
with tarfile.open(b/'webui.bz2') as tf: assert 'webui/index.html' in tf.getnames()
print('Metadata, 14 locales, frontend archive: PASS')
PY
ln -s "$base/init.d/$id.service" /etc/systemd/system/$id.service
/usr/bin/systemd-analyze verify "$base/init.d/$id.service"
"$base/bin/navidrome" --version
ldd "$base/bin/navidrome" || true
cat >/tmp/nginx.conf <<EOF
pid /tmp/nginx.pid;
events {}
http { server { listen 8080; include $base/nginx/$id.conf; } }
EOF
nginx -t -c /tmp/nginx.conf
nginx -c /tmp/nginx.conf
ffmpeg -v error -f lavfi -i sine=frequency=440:duration=1 -metadata album='Hermes QA' -metadata artist='Hermes QA' -metadata title='Synthetic test' /Volume1/$id-data/music/test.flac
chown "$id:$id" /Volume1/$id-data/music/test.flac
start_server() {
    runuser -u "$id" -- "$base/bin/navidrome" --configfile "$base/config/navidrome.toml" >/tmp/navidrome.log 2>&1 &
    server=$!
    for i in $(seq 1 60); do
        if curl -fsS http://127.0.0.1:8080/$id/app/ping >/dev/null; then return; fi
        sleep 1
    done
    cat /tmp/navidrome.log
    exit 1
}
stop_server() { kill -TERM "$server"; wait "$server" || true; }
start_server
curl -fsS http://127.0.0.1:8080/$id/ | grep -q 'Open music library'
curl -fsS http://127.0.0.1:8080/$id/app/ | grep -qi 'navidrome'
for i in $(seq 1 60); do
    count=$(python3 -c "import sqlite3; c=sqlite3.connect('/Volume1/$id-data/state/navidrome.db'); print(c.execute('select count(*) from media_file').fetchone()[0])")
    [ "$count" = 1 ] && break
    sleep 1
done
[ "$count" = 1 ]
if grep -q 'not recognized' /tmp/navidrome.log; then cat /tmp/navidrome.log; exit 1; fi
test "$(stat -c %u /Volume1/$id-data/state/navidrome.db)" != 0
stop_server
python3 - <<'PY'
import sqlite3
p='/Volume1/hermes-navidrome-data/state/navidrome.db'
c=sqlite3.connect(p); assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
c.execute('create table hermes_qa_marker (value text)'); c.execute("insert into hermes_qa_marker values ('retained')"); c.commit(); c.close()
print('Non-root startup, nginx routes, real FLAC indexing and SQLite integrity: PASS')
PY
chown "$id:$id" /Volume1/$id-data/state/navidrome.db
/tmp/control/preinst upgrade
/tmp/control/prerm upgrade
/tmp/control/postinst configure 0.65.0.0
"$base/bin/enable-apple-music"
start_server
runuser -u "$id" -- "$base/bin/navidrome" plugin info apple-music --datafolder "$base/data/persistent/state" --configfile "$base/config/navidrome.toml" > /tmp/plugin-info
grep -q 'Enabled:.*true' /tmp/plugin-info
grep -q 'Write access:.*false' /tmp/plugin-info
grep -q 'enable_album_images.*true' /tmp/plugin-info
stop_server
/tmp/control/prerm remove
/tmp/control/postrm remove
/tmp/control/postrm purge
python3 - <<'PY'
import sqlite3
c=sqlite3.connect('/Volume1/hermes-navidrome-data/state/navidrome.db')
assert c.execute('select value from hermes_qa_marker').fetchone()[0]=='retained'
assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
print('Upgrade, optional artwork opt-in, remove/purge data retention: PASS')
PY
echo 'Compatibility checks passed. TOS registration calls were simulated.'
