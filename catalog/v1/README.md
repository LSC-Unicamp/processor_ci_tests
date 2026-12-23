# Finite executable package catalog v1

`catalog.json` lists exactly 49 committed, byte-pinned test packages. Each entry gives
the package SHA-256, ISA requirement, reset PC, sparse LOAD ranges, tohost address,
completion rule, and cycle bound. The package JSON supplies the program bytes and
self-check oracle. Consumers must match a selected target's ISA, reset, memory map,
image loader, and tohost observer before running a package. A package's presence in
this catalog does not qualify a DUT or establish an execution target for a new core.

## Reviewed contents

- **47 ACT4 packages:** the 39 I and eight M tests selected from the pinned
  `sail-rv32-max` configuration in riscv-arch-test
  `6e8a45123f14cebfb3df151a0e7b849b4389b33b`. The exact configuration SHA-256
  is `f5a18703a12b667a1c66c0c28bb22f9e109fd70f3195a5c0b5f4e644251fdea2`.
  The builder produced 47 ELFs and 47 package JSONs. The existing validator
  passed 47 Sail reference executions and 47 host package checks. These are
  software-reference results; `hardware_execution` remains `pending`. The sample
  configuration advertises RV32IMC, but these 47 selected packages require only
  their individual `rv32i` or `rv32im` ISA strings. No C test was selected.
- **Two saved riscv-dv packages:** the committed RV32I arithmetic seed 5000 and
  Ibex reset-PC seed 9700 manifests from riscv-dv
  `f557b89ed6881a20515481a2585e9d004cd9642b`. Both manifests and companion
  artifacts pass `verify_saved_package`. Their recorded Spike reference validation
  is retained; no new riscv-dv generation or DUT replay was run for this catalog.

The Ibex seed 9700 manifest SHA-256 is
`1416ad3fda95b6943f628d22078819bc1547305e3e19f264771c4452fe22a2c9`.
Its `program.elf` had been ignored in the committed branch. This catalog force-tracks
the retained ELF copied from the existing local Tests worktree after confirming its
SHA-256, `e62f444350200e16e52f16ef511b51adae5185f68c3ead3b21cd049ef6cb7b90`,
equals the manifest's `provenance.elf_sha256`. It was not rebuilt in this work.

## Integrity check

From the repository root, run `python tools/validate_package_catalog.py`. It checks
all 49 digests, package schema and target facts, the ACT4 provenance revision, both
saved riscv-dv artifact sets, and the complete ACT4 package file list. The catalog
contains no raw build logs or temporary paths. The finite selection is a starting
package inventory, not full ACT4, riscv-dv, extension, or ISA coverage.
