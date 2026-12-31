---
name: gpu-development
description: Use when writing, building or testing code that runs on an accelerator - device kernels, device compile and link, device targets, device-code caches, software test devices - in a repository.
---

# GPU development

Device code is compiled, linked and tested differently from host code. These rules extend
`build-throughput` and `testing`; where silent, those hold. Reasons and excuses:
`references/rationale.md`.

## Building device code

- **Link once per process.** Code needing a device link is in a shared library, so each
  executable links an import library. *Not when:* one executable links the archive.
- **Keep device-link options private to the shared library that linked them.** A shared library
  whose device images are already linked exports host headers and its import library, never
  device-link flags; a consumer with no device units links as a plain host binary. *Not when:* the
  library is a static archive carrying unlinked device bitcode, or the consumer compiles its own
  device units.
- **Separate host-header visibility from device linking.** A target that includes accelerator API
  headers on the host alone receives the include path and host runtime import library without
  enabling a device compile pass or a device link pass. *Not when:* the target compiles device
  sources or links static archives containing unlinked device bitcode.
- **Tests and benchmarks link pre-linked shared libraries, not raw static archives carrying device
  bitcode.** Expose internal test seams through explicit internal exports or a dedicated compiled
  test-kernel helper instead of forcing every test binary to repeat the device link.
- **Development builds target the compute accelerator(s) intended for development;** package and CI
  jobs compile every shipped architecture. Do not emit an extra device backend pass for an
  incidental integrated display adapter whose toolkit happens to be present. *Not when:* the
  developer explicitly targets that integrated GPU or tests multi-vendor offload on that machine.
- **Bound device-link internal parallelism against available memory and concurrent edges.** Cap the
  device linker's parallel code-generation jobs from memory shared across concurrent edges rather
  than total installed RAM, and never leave it unset where the driver falls back to serial linking.
  *Not when:* the link carries one device module or runs alone on a high-memory machine.
- **Device code is optimised in every configuration,** Debug included. *Not when:* a debugging
  session needs a device debugger on one module; that build is a named configuration with its own tree
  (`build-throughput`, boundary 1), which the owner approves.
- **A kernel is instantiated in the module that owns it,** for the types it supports, and exposed
  through plain host functions; consumers, tests above all, include declarations, not its body.
  Split large kernel families into per-type or per-family device units, keep template bodies in
  private source headers, and verify relocatable-device-code requirements against standard device
  math headers before disabling relocatable device code. *Not when:* the kernel is a template over
  a user's type the module cannot list.
- **A bundled host-and-device object enters the compiler cache only after a trial** shows two
  cached builds produce identical slices. *Not when:* the unit has no device slice.
- **A unit that compiles device code stays out of a unity batch.** *Not when:* it is a small device
  unit measured to fit.

## Writing a kernel

- **Memory outlives the last command that uses it.** Memory a kernel reads or writes is freed after that
  command's completion is known, never after its submission.
- **A barrier is reached by every work-item of the group or by none,** so none stands in a branch or a
  loop whose condition differs between them.
- **Two kernels that may run at once never share a location one of them writes.** A dependency between
  them is stated, by an event or a queue in order; the order of the submitting lines is none.
- **What a device may lack is asked of it first:** double precision, 64-bit atomics, the size of a
  sub-group, the amount of local memory. The refusal is a status that names what is missing.
- **Errors that arrive later are handled.** A queue has a handler for asynchronous errors, and the wait
  that ends a piece of work rethrows them.

## Testing device code

- Sizes are those of `testing`: a kernel against its host reference is `medium`; whole scenes, scale
  and speed on real hardware are `large`.
- CI runs the `medium` tests on a software device, a graphics API or a compute implementation on the
  CPU; the owner's machine runs the same tests on the real one. Neither run alone shows both.
- A test whose device is absent is reported as skipped, never passed.
- A kernel is checked against its host reference, with a derived tolerance, as "Oracles and tolerances" in `testing` (`references/oracles.md`) says.
