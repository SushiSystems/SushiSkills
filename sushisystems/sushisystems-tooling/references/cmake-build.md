# CMake and build policy at Sushi Systems

Read this alongside `build-throughput` and `gpu-development` when changing a Sushi C++ repository's
CMake files, build targets, SYCL offload configuration, precompiled headers or package builds.

## One shared CMake policy through `sushicore`

`sushicore` ships the shared CMake policy folder (`sushicore/cmake/`), and `CMakeDriver.configure`
adds it to `CMAKE_MODULE_PATH` automatically. Every Sushi C++ CMake repository requires CMake 3.29
or later (`CMAKE_LINKER_TYPE LLD`) and calls `include(SushiBuild)` instead of maintaining local
copies of toolchain bootstrap, ABI pinning, linker setup, debug-info level, sanitizers, precompiled
headers or SYCL target wiring.

| Helper | Owns |
| --- | --- |
| `sushi_toolchain_bootstrap()` | Pre-`project()` Windows vcpkg toolchain and default `clang++` selection |
| `sushi_build_policy()` | `CMAKE_LINKER_TYPE LLD`, `compile_commands.json`, `-Xarch_host -gline-tables-only` in Debug |
| `sushi_pin_abi()` | `MultiThreadedDLL`, `CMAKE_MAP_IMPORTED_CONFIG_DEBUG`, `_ITERATOR_DEBUG_LEVEL=0` |
| `sushi_sanitizers()` | Host-only sanitizer target with `-Xarch_host` wrapping on SYCL compilers |
| `sushi_precompile_headers()` | Shared STL and extra precompiled headers (`REUSE_FROM` donor target per flag group, skipping `DEVICE_SOURCES`) |
| `sushi_sycl_target()` | Per-source intel-llvm device compilation, separated host-header mode (no device link) and bounded device-link parallelism |
| `sushi_unity_tests()` | Batches of host test units, with device sources left out |
| `sushi_header_checks()` | One generated unit per public header, behind an option |
| `sushi_vcpkg_disable_applocal()`, `sushi_vcpkg_deploy_runtime()` | One staging of the vcpkg runtime libraries per output directory |
| `sushi_test_support()` | The include path of `tolerance.hpp` and the other shared test headers |
| `sushi_tier_libraries()` | Tier shared libraries (`<prefix>_<tier>_tier`) and `SUSHI_WHOLE_ARCHIVE` on Windows |

A project-specific CMake module holds only what belongs to that repository's own domain (such as
layer tables or domain options). A build-policy capability that more than one repository needs is
added to `sushicore/cmake/` once. The full list, with arguments, is SushiCore's
`source/sushicore/cmake/README.md`.

## Measured SYCL and Windows toolchain constraints

- **Never enable `-fno-sycl-rdc` on intel-llvm.** The intel-llvm `<cmath>` wrapper declares device
  math functions `SYCL_EXTERNAL`, which requires relocatable device code. Compiling with
  `-fno-sycl-rdc` fails on any device unit that includes `<cmath>` (verified on SushiEngine,
  `B-678`).
- **Windows AMD offload uses `-fuse-ld=lld`, not `-fuse-ld=lld-link`.** The AMD device link rejects
  `-fuse-ld=lld-link`; passing `-fuse-ld=lld` lets the driver select `lld-link` for the host and
  `lld` for the AMD device pass.
- **Do not publish `-fsycl` link options `PUBLIC` from shared libraries.** `SushiBLAS::sushiblas`,
  `SushiRuntime::SushiRuntime`, `SushiAI` shared libraries and `SushiEngine` tier DLLs link their
  own device images privately. A target that only includes `<sycl/sycl.hpp>` on the host to pass
  queues or buffers into a shared library takes the SYCL include path and host runtime import
  library without `-fsycl` on its link line.
- **Bound `-fsycl-max-parallel-link-jobs`.** Leaving it unset serialises split device modules at
  one job per link; sizing it from `TOTAL_PHYSICAL_MEMORY / 700` spawns up to 12 concurrent
  `ptxas -O3` jobs per link on a 12-thread, 15 GB Windows host and causes paging. Size the default
  from available memory shared with concurrent `build_gate` edges (or override via
  `SUSHI_SYCL_DEVICE_LINK_JOBS`).
- **Keep header checks off in default and package builds.** Unconditional `*_header_check` object
  targets accounted for 39% to 47% of compiles in SushiRuntime and tripled compile counts in
  SushiLog and SushiProfiler. Gate them behind an explicit `*_HEADER_CHECKS` option defaulting to
  `OFF` (or a dedicated non-default target).
- **Avoid double compilation of shared and static libraries.** When a repository ships both
  `<lib>` (`SHARED`) and `<lib>_static` (`STATIC`), share visibility-invariant sources through an
  `OBJECT` library and recompile only the thin export-boundary sources.

## Tooling consistency on a developer workstation

- **One editable `sushicore` install.** Every repository's `CMakeCache.txt` launcher must point to
  the same `sushicore/build_gate.py`. Mixing an editable checkout with a stale `site-packages` wheel
  causes divergent gate behaviour across repositories.
- **Install `ccache` on the machine.** No `setup` installs it; each module's `doctor` warns when it is
  missing. `build_admission.py` wires `--cache`
  only when `ccache` is found on `PATH` or configured via `ccache_exe`; without `ccache` installed,
  every repository runs uncached.
- **PowerShell CLI aliases.** Windows PowerShell binds `sl` to `Set-Location` and `sp` to
  `Set-ItemProperty`. In PowerShell scripts, invoke `sl.exe` / `sp.exe` or run
  `python -m sushicore.backlog` / `python -m sushicore.design`.
