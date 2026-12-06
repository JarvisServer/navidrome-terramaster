# Validation — 2026-12-06

Candidate: Hermes Navidrome 0.65.0.1 beta, amd64, upstream binary 0.65.0 (b2debbb3).

Executed in a disposable Ubuntu 22.04 container on x86-64:

- Official Navidrome archive SHA-256 verified against the upstream release digest.
- Official Apple Music plugin 0.2.0 SHA-256 checked against a pinned digest.
- Debian archive built and extracted successfully; lifecycle script syntax checked.
- config.ini identities and architecture, 14 non-empty language sections, UTF-8 and frontend archive checked.
- systemd unit syntax/dependencies checked with systemd-analyze verify.
- nginx configuration parsed successfully; launcher and reverse-proxied UI returned successfully.
- Navidrome started as the dedicated non-root user and indexed a generated one-second FLAC.
- No unrecognized configuration keys in server startup.
- SQLite integrity check passed.
- Upgrade scripts retained a database marker.
- Optional Apple Music helper discovered, configured and enabled the official plugin with album images enabled and library write access denied.
- Remove and purge scripts retained the shared-folder database and its marker; integrity remained OK.

TOS-created user, volume mapping, shared-folder creation and systemctl calls were **simulated** in this container. The test did not boot systemd or enforce its mount namespace sandbox. No production library or credentials were used.

Pending before stable release: clean TOS 7 App Center installation, user creation timing, platform service/nginx registration, shared-folder ACLs, start/stop/reboot through App Center and end-to-end playback/transcoding using a client. No version was submitted to TerraMaster for review. The license audit blocked distribution and the installable beta was withdrawn; see LICENSE-AUDIT.md. Functional checks do not establish licensing compliance.

The user's existing OutkastM-based Navidrome installation was not replaced by this candidate.
