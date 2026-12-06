# License and source audit — 2026-12-06

**Final decision for candidate 0.65.0.1: BLOCKED for distribution and TerraMaster version submission.** The audit is complete as a review of this candidate. Remediation is not complete. This report does not certify full legal compliance or claim that every uncertainty establishes an infringement.

The installable `.deb` has been withdrawn from the public beta release. The source archives, checksums and this evidence remain available for previous recipients. The installed Navidrome service on the owner's NAS was not changed by this audit. No version has been submitted to TerraMaster for review; the developer application record was created earlier.

## Object reviewed and provenance

| Object | Evidence |
|---|---|
| Hermes package | `hermes-navidrome_x86_64.deb`, version `0.65.0.1`, 20,276,200 bytes |
| Package SHA-256 | `41f34b7f20133aea43a03553bf62825ecba044b59f209598375a723d1e352963` |
| Navidrome | Official standalone Linux amd64 release 0.65.0; packaged executable is byte-for-byte identical to the executable extracted from the verified official archive |
| Executable SHA-256 | `5b2f75e996207354535dec7cc2bdeed3d8fd5321c9e08d814a837139f8ada8df` |
| Upstream source revision | `b2debbb31c4c75cfede0c9f757c1abd03de476d4`; embedded build metadata reports `vcs.modified=false` |
| Go toolchain reported by executable | `go1.27.4`; `CGO_ENABLED=1`; tags `netgo,sqlite_fts5`; external static link flags include `-static -latomic` |
| C compiler evidence | ELF `.comment`: `GCC: (Debian 14.2.0-19) 14.2.0`; executable has no dynamic interpreter/dependencies |
| Optional Apple Music plugin | Official 0.2.0 `.ndp`; SHA-256 `3682751e72caa5cc46b3f7ab70de70ea026f0a38a47f780b2d2b4922ed0ad154` |

The audit checked the actual package, official archives, embedded executable build information, upstream source manifests/build scripts, downloaded module sources and npm packages. It did not rebuild the upstream executable, reconstruct its full linker map, or prove bit-for-bit reproducibility. Byte identity with the official binary establishes provenance, not compliance of our redistribution.

## Results

| Check | Result and implication |
|---|---|
| Main license | **Verified:** Navidrome's v0.65.0 LICENSE is GNU GPL version 3. Earlier packaging documentation incorrectly called it AGPL; that description was corrected. No claim is made here about an SPDX `-only`/`-or-later` suffix beyond the applicable upstream notices. |
| Plugin license | **Verified:** the Apple Music plugin v0.2.0 supplies GNU GPL version 3. Both original license texts are present in the candidate. |
| Packaging license | **Verified:** MIT is limited to the independent Hermes packaging code. It does not replace the licenses of Navidrome, the plugin or their dependencies. |
| Upstream identity | **Verified:** the package describes Hermes as the independent packager, links upstream, and uses an independently created launcher icon. It does not claim endorsement by Navidrome or TerraMaster. Upstream program/UI contents were not edited. |
| Top-level source availability | **Verified but insufficient alone:** versioned Navidrome and plugin source archives are public beside the release. They contain manifests and build scripts, but not a demonstrated complete closure of the preferred source for every embedded component. |
| Go dependency inventory | **Verified:** 151 module/version combinations fetched across server/plugin manifests; 100 dependencies identified in the server executable's build metadata, including the go-taglib replacement. All 100 source module `h1` checksums match the executable metadata. A notice file was located for each of those 100 modules. These notices were collected for review; this does not establish that the original `.deb` satisfies every notice requirement. |
| Frontend inventory | **Verified with limits:** 966 installed npm packages; 695 are not marked `dev` in the lockfile. These are build/install inventory counts, not counts of code actually shipped after bundling and tree shaking. 32 entries still have no separately collected notice file, including 24 not marked `dev`. A missing LICENSE file alone does not establish infringement: text may occur in README files, source headers or bundled JavaScript. No complete source-to-shipped-bundle notice mapping was established. |
| Embedded font | **Verified:** `Unbounded-Variable.woff2`, version 1.701, is present byte-for-byte in the executable. Its metadata identifies SIL OFL 1.1 and the Unbounded Project Authors, but contains a license statement/link rather than the full OFL text. The matching original copyright and full OFL text were recovered from Google Fonts and included in the review collection. Include them in a corrected package; the font remains under OFL, not GPL/MIT. See `FONT-AUDIT.json`. |
| Notice delivery | **Blocking:** the candidate's external `licenses` directory contains only upstream `LICENSE`, `README.md`, `APPLE-MUSIC-LICENSE` and `PROVENANCE.json`. Some notices may be embedded in the binary/UI, but delivery of all required notices/copyright statements has not been demonstrated. A review collection is now published separately; it is explicitly incomplete. |
| Preferred source for embedded/generated code | **Blocking:** top-level source archives and Go/npm manifests alone do not demonstrate complete Corresponding Source. The specific nested components below need to be supplied or clearly linked with verified versions and usable build/replacement instructions. |
| Static C libraries and relinking | **Blocking:** the standalone build explicitly uses static glibc. The exact glibc/runtime inputs and an adequate source/relink compliance route for the distributed object were not established. The GCC version string alone cannot identify all linked library versions. GPL's System Libraries exclusion must not be treated as automatically satisfying separate LGPL obligations. |
| FFmpeg | **Verified scope:** the package declares system FFmpeg as a dependency and does not bundle an FFmpeg executable. This audit therefore makes no licensing claim about TerraMaster's separately supplied FFmpeg build. |
| Artwork and external services | **Verified scope:** no downloaded album artwork, music, user database, API keys or NAS credentials are included in the package. The optional artwork plugin is disabled by default. Its software license does not itself grant rights in third-party artwork. |

## Embedded components that require explicit source coverage

1. **go-taglib / TagLib.** The executable uses `github.com/deluan/go-taglib v0.0.0-20260913142955-d55e0c9353cb`, whose wrapper license is LGPL 2.1. The module contains compiled `taglib.wasm` and a C++ wrapper, not the complete TagLib submodule source. The upstream Git tree pins the TagLib submodule to `deadc2990767dfbda0701e0ab35fdeea653db08f`. The build applies `tstring-wasm.patch` and uses WASI/CMake/Binaryen. Supplying only the Go module's WASM object is not equivalent to supplying the preferred C++ source and control scripts. Preserve upstream license choices/notices and document rebuilding/replacing the embedded library.
2. **Extism runtime.** `github.com/extism/go-sdk v1.7.1` embeds `extism-runtime.wasm` (3,474 bytes), with version file `v1.7.0`. The SDK archive alone was not shown to provide the preferred source/build instructions for that object. The SDK also contains test WASM fixtures; their presence in the module cache is not evidence that all fixtures are embedded in Navidrome.
3. **libwebp.** `github.com/gen2brain/webp v0.6.4` contains generated Go/WASM code. Its Makefile specifies `LIBWEBP_VERSION = v1.6.0`, WASI compilation and `wasm2go`. Preserve the libwebp notices and provide/identify the original C source and generation instructions, rather than treating generated Go as the only preferred source.
4. **Static C and compiler runtimes.** Upstream's standalone Docker build uses `golang:1.27-trixie`, installs target `gcc`, `g++`, `libc6-dev` and `zlib1g-dev`, and links with `-static -latomic`. The unpinned image tag and package names do not prove which object files were actually linked. Establish those inputs and applicable exceptions/obligations, or create a new controlled build whose inputs and relinking procedure can be documented. This report does not assert that every installed build dependency was linked.
5. **Apple Music WASM toolchain.** The plugin's release workflow specifies TinyGo 0.40.1 and `make package`; the source archive includes that workflow and Makefile. Downloaded Go module versions were inventoried, but the complete set of TinyGo/WASI runtime code included in the actual plugin object was not established by this review.

## Required remediation before another installable release

- Produce a reviewed mapping from the actual distributed server, UI and plugin to their licenses, original copyright statements and required NOTICE files. Resolve the 32 notice-file candidates in `LICENSE-AUDIT.json`, distinguishing build-only packages from shipped code. Include the required material with the release/package.
- Assemble a versioned Corresponding Source distribution or equally accessible, clearly documented source locations covering the actual preferred source and all required control scripts, including nested/generated dependencies. Go proxy URLs in `GO-DEPENDENCIES.json` use the required uppercase escaping and checksums; they are inventory aids, not a declaration of completeness.
- Establish a workable rebuild/replacement/relink route for copyleft components, including the static C libraries, and validate it from a clean environment. A different executable or package must receive a new version and checksum; do not silently replace 0.65.0.1.
- Preserve source access for prior recipients. Do not hide or delete the existing source release when withdrawing the installable asset. Before uploading to TerraMaster, check its distribution terms and source/notice delivery path against the completed package.
- Rerun the appropriate functional checks after package changes. Independent clean-TOS tests listed in `VALIDATION.md` remain necessary; functional QA does not establish license compliance.

## Evidence and limits

`LICENSE-AUDIT.json` records hashes, counts, unresolved notice entries and the decision. `GO-DEPENDENCIES.json` and `NPM-DEPENDENCIES.json` retain versions, source locations, available license declarations and collected notice paths. `FONT-AUDIT.json` records fontTools-extracted name records, the font hash, exact presence in the executable and the pinned original OFL notice location/hash. `license-review-materials-0.65.0.1-final.tar.gz` contains the collected upstream notice files and inventory; its README explicitly says it is incomplete. `audit_licenses.py`, `fetch_notices.py` and `collect_license_evidence.py` document the collection process. The earlier review collection is retained as a historical snapshot. No production user data was used.

This was a technical compliance-readiness audit, not a line-by-line legal analysis of every source file, font, image, transitive runtime and contractual term. Declared SPDX identifiers are evidence, not proof of compatibility. LGPL/MPL dependencies were not automatically classified as incompatible with GPLv3. No permission request was sent to upstream maintainers or other third parties.

## Primary references

- [Navidrome v0.65.0 LICENSE](https://github.com/navidrome/navidrome/blob/v0.65.0/LICENSE), especially sections 1, 4 and 6(d): source definition, preserving notices and equivalent access to Corresponding Source.
- [Apple Music plugin v0.2.0 LICENSE](https://github.com/navidrome/apple-music-plugin/blob/v0.2.0/LICENSE) and [release workflow](https://github.com/navidrome/apple-music-plugin/blob/v0.2.0/.github/workflows/create-release.yml).
- [Upstream server dependency manifest](https://github.com/navidrome/navidrome/blob/v0.65.0/go.mod) and [build Dockerfile](https://github.com/navidrome/navidrome/blob/v0.65.0/Dockerfile).
- [go-taglib LICENSE](https://github.com/deluan/go-taglib/blob/d55e0c9353cb2868aea5b75d4aa0def9eefbad73/LICENSE), [pinned submodule tree](https://api.github.com/repos/deluan/go-taglib/git/trees/d55e0c9353cb2868aea5b75d4aa0def9eefbad73) and [build script](https://github.com/deluan/go-taglib/blob/d55e0c9353cb2868aea5b75d4aa0def9eefbad73/build/build.sh).
- [libwebp wrapper build instructions](https://github.com/gen2brain/webp/blob/v0.6.4/lib/Makefile).
- [Unbounded original copyright and OFL 1.1](https://github.com/google/fonts/blob/ca71f3524c547bb503e6fbc025ec7b8a088f4aff/ofl/unbounded/OFL.txt). The collected font is 259,144 bytes, SHA-256 `0bc1485a9593ca9f452ca78951c81e553a9e361ecd49e07c37da8ea1d27dacc1`.

Status of the TerraMaster submission: developer application created; candidate parsed in the version wizard; **final Submit was not performed**. Earlier wording in `VALIDATION.md` suggesting submission had occurred was corrected.
