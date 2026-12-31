# C++: the eight slots

What the doctrine leaves to the language. Read the slot your step touches; the rules of the code
itself are in `../SKILL.md`, and [examples](examples.md) shows them applied.

## Layout

The trees are those of `repository-layout`: `include/<Project>/...` for the surface, `source/` for the
rest, `tests/` as their mirror. The build is CMake; a module declares its target, its public and its
private dependencies in its own `CMakeLists.txt`.

## Style

`.clang-format` decides the format and is run by the check or the editor, never by eye. The blank line
in an empty body needs `KeepEmptyLines: {AtStartOfBlock: true}`, and `AtEndOfBlock: true` in a release
of clang-format that knows it. Include groups are kept as written: `SortIncludes: false`,
`IncludeBlocks: Preserve`. `const Buffer& buffer` and `Node* parent`: a pointer or reference binds to
the type. Access specifiers are indented one level inside the class, members one level further.

| Kind | Example |
| --- | --- |
| File, folder | `physics_world.hpp` |
| Namespace | `Project::Physics` (project root first) |
| Internal namespace | `Project::Physics::Detail` |
| Class, struct, alias | `PhysicsWorld`, `BodyID` |
| Enum | `enum class ShaderStage : std::uint8_t` |
| Enumerator | `ShaderStage::Vertex` |
| Function, method | `add_body`, `read_wave_file` |
| Local, parameter | `sample_rate` |
| Private or protected member | `pending_bodies_` |
| Public struct field | `position` |
| Constant (`constexpr`, `static const`) | `K_ECS_LOG_CATEGORY` |
| Template parameter | `Real`, `Projection` |
| Macro | `PR_ASSERT`, `PR_LOG_WARN` |

- Bool queries: `is_empty`, `has_backward_rule`.
- Acronyms in `PascalCase` names: `BodyID`, `BLAS::fold`, never `BodyId` or `Blas`; a plural
  adds a small `s`: `TaskIDs`. In `snake_case` an acronym is lower case: `body_id`,
  `usm_kind.hpp`.

## Comments

Doxygen, as `source-comments` writes it: `/** */` blocks with `@brief`, `///` for a single line on a
member, `/**< */` on enumerators and aligned fields.

## Public surface

A header a consumer can include after an install, outside a `Detail` namespace. What an internal
module offers under its `include/` is not public (`repository-layout`, `INTERNAL_MODULES.md`). A
deprecated name carries `[[deprecated("use <replacement>")]]`.

## Version source

`project(<Name> VERSION x.y.z)` in the root `CMakeLists.txt`; `version.hpp` is generated from it.

## Paths and exports

A path is `std::filesystem::path` from the argument to the file call. `path::string()` converts to the
machine's code page on Windows and loses characters; text for people or files comes from
`generic_u8string()`. A shared library exports with `<PREFIX>_API`, whose macro the platform
portability skill holds, where installed.

## Testing

GoogleTest. The suite's name opens with its size and names the unit; the test's name is the promise:
`TEST(Small_TensorShape, RejectsANegativeExtent)`, `TEST_F(Medium_Gemm, MatchesTheHostReference)`.
Rows are `TEST_P` or `TYPED_TEST`. A sized suite is read by the build, which sets the label and the
timeout; one with no size fails the build.

1. **One program per module**, linking that module and what it uses. CTest gets one entry per shard of a
   program, sharded with `GTEST_TOTAL_SHARDS` and `GTEST_SHARD_INDEX` to about 10 s each; the results of
   the cases come from gtest's XML. `gtest_discover_tests` is kept only for a program that needs a
   process per case, such as death tests, and the program says why. A shard's timeout is its size's
   timeout times its number of cases.
2. **The device comes from the program.** The runtime and the queue are made once, before the first
   test, in an `Environment` registered from the program's own `main`; the one fixture base of the
   module hands them to a test. A shard on a real accelerator declares `RESOURCE_GROUPS gpus:1`, and the
   test command hands CTest a resource file with one slot per accelerator. A shard on a software device
   needs no slot.
3. **Contract tests** are one `TYPED_TEST` or `TEST_P` suite, `<Port>Contract`, instantiated once per
   implementation.
4. **A `static_assert`** is in `compile_<name>.cpp` beside the unit's test file.
5. **An independent file read** (`std::ifstream` on the bytes) checks a writer, never the module's own
   reader.

## Logging

Each project has one front: its project, one category per module in `<module>_log_category.hpp`, and
its macros `<PREFIX>_LOG_<LEVEL>(category, "format {}", value)`. The front holds no queue, thread or
sink and re-exports nothing of the logger, since a call such as "replace the sink" acts on the whole
process and a project-named copy would hide that. The logger's own formatter writes the text: no
`std::format`, no concatenation, no format specification. A macro past the compile-time ceiling
compiles to `((void)0)`. A throw macro only throws; a logging macro takes the caller's category.

```cpp
inline constexpr LogProject K_ACME_LOG_PROJECT{"acme", "AC_LOG_LEVEL"};
inline constexpr LogCategory K_ECS_LOG_CATEGORY = make_log_category(K_ACME_LOG_PROJECT, "ecs");

AC_LOG_WARN(K_ECS_LOG_CATEGORY,
            "archetype {} rejected component {}: already {} components, limit {}",
            archetype_id, component_name, count, K_MAX_COMPONENTS);
```

Source: not compiled

A failure made into a status at a boundary is logged there, once:

```cpp
try
{
    device.wait();
}
catch (const std::exception& error)
{
    AC_LOG_ERROR(K_SCHEDULER_LOG_CATEGORY, "wait() threw '{}'; the event completes with an error",
                 error.what());
    return EventStatus::CompletedWithError;
}
```

Source: not compiled
