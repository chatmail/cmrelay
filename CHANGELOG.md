
## [0.10.0] - 2026-12-24, chatmail/relay 1.14.0-10-g49ddfe4c

### Features / Changes

- use P-384 TLS certs by default.

### Miscellaneous Tasks

- sync: bump to chatmail/relay 49ddfe4 with filtermail v0.8.1.
  - queue at most one push notification per address and device token,
    so an unreachable notification server no longer fills the queue (chatmail/relay#1104)
  - accept SRV records with weight 0, the only one some DNS providers support (chatmail/relay#1102)
  - reject messages that do not have exactly one `From` header (chatmail/filtermail#314)
  - implement SMTP dot-stuffing (chatmail/filtermail#320)
    without flushing after every line of a message (chatmail/filtermail#326)
  - answer GET /mxdeliv with 404, which makes a relay harder to fingerprint (chatmail/filtermail#317)
  - build filtermail with the crates.io release of vdkim instead of a git one (chatmail/filtermail#318)
  - remove OpenDKIM from the incoming mode graph in filtermail's README (chatmail/filtermail#316)

- add item lists from commit messages to git-cliff changelog.


## [0.9.0] - 2026-12-17, chatmail/relay 1.14.0-6-g30c0b82c

### Features / Changes

- let filtermail v0.8 do DKIM signing and drop OpenDKIM.

### Documentation

- mark manuals built from unreleased commits.
- link the release and its installers from the front page.

### Miscellaneous Tasks

- point links and release tooling at chatmail/cmrelay.

## [0.8.2] - 2026-12-15, chatmail/relay 1.14.0-5-g30d86991

### Miscellaneous Tasks

- sync: bump to chatmail/relay 30d8699 commit which limits number of
  device tokens to 10.

## [0.8.1] - 2026-12-15, chatmail/relay 1.14.0-4-gf77eac60

### CI

- release: publish per-platform installers from one job instead of matrix jobs.
- before publish verify upgrading of signed new releases from old releases.


## [0.8.0] - 2026-12-14, chatmail/relay 1.14.0-4-gf77eac60

### CI

- CI runners moved to different hosting.

### Features / Changes

- sign releases with an SLH-DSA key besides the Ed25519 one, and require both on upgrade.

### Miscellaneous Tasks

- installer: sync from nixpkgs.
- ci: use contained uv on runners instead of downloading installa action from github.
- update to chatmail/relay f77eac60761e418d06ed2ffc145383db654e96a5.
- installer: bump nginx from 1.30.8 to 1.30.9.


## [0.7.0] - 2026-12-08, chatmail/relay 1.14.0

### CI

- use released cmlxc and its incus action.
- upload local PR artifacts to github.
- use merl1's artifact store to pass built installers between jobs.

### Features / Changes

- add postqueue, postsuper, postcat and mailq commands.
- a new "cmrelay --version" now prints own and chatmail/relay version.
- name the commit of a dev build in its version.

### Miscellaneous Tasks

- various cleanups for release process and docs.
- one line and indirection less.
- bump version.
- update to chatmail/relay 824b5ec44400bea2b49b49ee1ae4613ba585dcab.
- update to relay 1.14.0 (e53a1b0af24efc227c7c9eccf9fd34c148713141).


## [0.6.0] - 2026-11-23

### Features / Changes

- installer: verify-cmrelay-signature checks install files signatures.

### Fixes

- status: count a unit restarting in a loop as not running.
- make sure unbound is restarted after hand back.
- prechecks: refuse a deploy while another service uses port 53.
- bump nixpkgs 26.05 to 2026-11-21.

### Miscellaneous Tasks

- also use the cache for releases for now.
- installer: chore-bump-nixpkgs lists the packages whose versions changed.
- improve chore-sync-from-relay to highlight doc changes.
- update to chatmail/relay 8a7dcba595b397473b6db7637876f1b79fd22bb5.

### Other

- simplify getting started and create a dedicated takeover page.

### Tests

- installer: run chatmail/relay cmdeploy tests in the full cmlxc round.


## [0.5.0] - 2026-11-21

initial signed release of cmrelay, the single-file chatmail relay installer
