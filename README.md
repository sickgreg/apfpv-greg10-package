# apfpv-greg10-package

Integration payload for the APFPV Greg10 firmware targets.

This repo is the home for shared non-daemon runtime content that is used by the
`apfpv-greg10` Buildroot package.

## Scope

This repo intentionally contains:

- shared init scripts
- shared helper scripts
- shared web UI / CGI glue
- shared network defaults
- firmware-coupled sensor blobs
- firmware-coupled kernel modules

This repo intentionally does not contain the daemon source trees. Those remain
in their own repos:

- `aalink`
- `aalink_idr5`
- `air_man_ap`
- `msposd`

## Layout

- `payload/common/`
  Shared integration files that install directly into the target filesystem.
- `payload/sigmastar-4.9.84/`
  Firmware-coupled payload for the SigmaStar 4.9.84 kernel line.

The directory tree under each payload subtree mirrors the target filesystem to
keep package install logic simple.
