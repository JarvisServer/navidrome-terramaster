# Navidrome (Hermes) for TerraMaster TOS 7

Independent community packaging by **Hermes**. This is not an official Navidrome or TerraMaster release and is not the OutkastM package. Upstream Navidrome 0.65.0 is distributed unmodified with its original GPLv3 license and upstream source archive.

**Candidate withdrawn after license audit:** the completed review found unresolved source/notice/relinking requirements. The installable 0.65.0.1 download has been withdrawn; source archives and audit evidence remain available. No version was submitted to TerraMaster for review. See [LICENSE-AUDIT.md](LICENSE-AUDIT.md) for the findings and required remediation. This candidate is not ready for redistribution.

## Requirements and installation

The following describes the withdrawn candidate, not an available or approved installation. Target: TOS 7.0 or later, x86-64/amd64. Package ID: `hermes-navidrome`; version: `0.65.0.1` (beta). The system FFmpeg package is a declared dependency. TOS registration assumptions still need a clean-device test.

Open Navidrome from App Center. The launcher links to `/hermes-navidrome/app/`. Subsonic clients can connect to `http://NAS-IP:14533/hermes-navidrome/app`. Create the first administrator account yourself; no credentials are supplied with the package.

The installer creates the `hermes-navidrome-data` shared folder on the same volume selected for the application. Put your music in its `music` subdirectory. Library databases and settings live in `state`. Grant yourself access through TOS shared-folder settings. Grant the dedicated service account read access through TOS before adding a different library path. Never make your music world-writable.

## Existing Navidrome installations

This package has a distinct identity and port. It does **not** copy, remove, or import another package's library or credentials. Back up the old data and plan migration separately. Do not copy a running SQLite database. The old OutkastM package remains managed independently.

## Album covers

Local folder art and embedded images work without external services. The official Apple Music plugin 0.2.0 is bundled as an optional component, disabled by default.

After the first successful startup, a NAS administrator can opt in by running:

```sh
/usr/local/hermes-navidrome/bin/enable-apple-music
```

This briefly stops the service, configures album artwork only, denies library write access, enables external lookups and restarts the service. Artist and album names are sent to Apple Music; the plugin uses HTTP and its local key-value cache. All libraries/users are included. No API key is required. Matching is not guaranteed for every album.

To opt out, set `EnableExternalServices = false` in `config/navidrome.toml`, disable the plugin using Navidrome's administrator interface and restart from App Center. Existing downloaded artwork may remain cached.

## Permissions

| Permission | Reason |
|---|---|
| TCP 14533 | Music UI, streaming and Subsonic API; no automatic router forwarding |
| TOS nginx `/hermes-navidrome/` | App Center launcher and reverse proxy |
| User/group `hermes-navidrome` | Non-root service isolation |
| Shared folder `hermes-navidrome-data/music` (read-only at runtime) | User's music library |
| Shared folder `hermes-navidrome-data/state` (read/write) | Persistent database, playlists and artwork |
| Application `data/cache` and `logs` (read/write) | Regenerable cache and logs |
| Outbound network (optional) | User-enabled metadata providers, podcast/radio/client features |

No privileged execution, Docker socket, automatic cross-application data access or system-wide permission changes. The systemd service uses `NoNewPrivileges`, `ProtectSystem=strict`, `ProtectHome` and resource limits (2 CPU cores / 2 GiB).

## Upgrades and removal

Debian preserves the configuration as a conffile. Upgrades stop the dedicated service before replacement and retain the shared folder. Uninstall/purge preserves the shared folder intentionally; remove it yourself through TOS only when you no longer need your library state. Back up `state` and configuration before upgrading. Database downgrades require a matching backup.

## Build and verification

On Linux with Python 3 and dpkg-deb:

```sh
python3 build.py
```

The build downloads the upstream official release, verifies its GitHub SHA-256 digest, includes upstream licenses and generates a `.deb`, checksum and source archives in `dist`. The Apple Music plugin digest is pinned. No local NAS data, credentials, paths or private keys are packaged.

`qa/` contains an isolated Ubuntu 22.04 compatibility test with mocked TOS platform registration. It does not replace testing App Center installation, service management, shared-folder ACLs and nginx registration on a clean TOS 7 machine. See `VALIDATION.md` for the actual results and outstanding checks.

## Source and license

Navidrome: https://github.com/navidrome/navidrome/tree/v0.65.0 (GNU GPLv3; bundled LICENSE).

Apple Music plugin: https://github.com/navidrome/apple-music-plugin/tree/v0.2.0 (GNU GPLv3; bundled upstream license).

The upstream source archives are included as release assets. The audit found that these archives alone do not establish complete Corresponding Source or notice/relinking compliance for embedded dependencies; see [LICENSE-AUDIT.md](LICENSE-AUDIT.md). Upstream build instructions: https://www.navidrome.org/docs/installation/build-from-source/ . Packaging source is in this repository under the MIT license, which does not relicense Navidrome or its plugin. No upstream endorsement is implied. Support for packaging: repository Issues; upstream documentation: https://www.navidrome.org/docs/ .

## Changelog

2026-12-06 — 0.65.0.1 beta: initial independent TOS 7 amd64 candidate, subsequently withdrawn after license/source audit. Packaging build script and functional validation retained for review.
