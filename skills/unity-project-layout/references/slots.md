# C# in Unity: the eight slots

What the doctrine leaves to the language. Read the slot your step touches; the rules are in `../SKILL.md`.

## Layout

[layout.md](layout.md) holds the trees, the assemblies and the references each may have.

## Style

`.editorconfig` decides, read by the editors and by `dotnet format`: 4 spaces, 100 columns, braces on their
own line.

| Kind | Example |
| --- | --- |
| Type, method, property, event, enumerator | `ProjectileFlight`, `AddShell`, `IsEmpty` |
| Interface | `ITerrainQuery`, with the `I` that C# expects |
| Private field, serialized or not | `shellCount` |
| Local, parameter | `muzzleVelocity` |
| Constant, `static readonly` | `MaxShells` |
| Namespace | The assembly's name, then the folder; `.Editing` for an `Editor` folder |

A serialized field is `[SerializeField] private`, never public. Renaming one keeps its data with
`[FormerlySerializedAs("oldName")]`.

## Comments

Doxygen, as `source-comments` writes it for C++: the licence box, the `@file` block, and `/** @brief ... */`
on names. No XML `<summary>`.

## Public surface

`public` in `Core`, and in a feature only what `App` wires; everything else is `internal`, seen by its test
assembly through `InternalsVisibleTo`. A deprecated name carries `[Obsolete("use <replacement>")]`.

## Version source

`bundleVersion` in `ProjectSettings/ProjectSettings.asset`, read as `Application.version`.

## Paths and exports

A path is built with `Path.Combine` from `Application.persistentDataPath` for what the game writes and
`Application.streamingAssetsPath` for what it ships. The second is a URL on Android, so it is read through
a web request there. A native library is called with `[DllImport]` in one class of `Integrations/`.

## Testing

NUnit through the Unity Test Framework. `<path>/<Name>.cs` has `Tests/<path>/<Name>Tests.cs`; `Legacy/` and
`Content/` have none. One test assembly per mirrored code folder,
`<Company>.<Product>.Tests.<Feature>.<Folder>`, references that folder and its references. `Simulation` and
`Editor` run in EditMode, `View` in PlayMode; a test of two features is `App`'s.

The size is a category on the fixture class, `[Category("small")]`, `"medium"` or `"large"`, and the
assembly's shared base fixture sets `[Timeout]` from it. A GameObject made and destroyed in an EditMode
test is `small`. A `[UnityTest]`, a yielded frame or a loaded scene is at least `medium`. A method's name
states the promise: `RefusesAShellWithNoFuse`. Rows are `[TestCase]`. Data is in `Fixtures/<Name>/` and
expected outputs in `Goldens/<Name>/`, beside the test.

## Logging

One logger behind an interface of `Core`, taken by the constructor or set by `App`, with a category per
assembly. The implementation that calls `Debug.Log` is the only code that names it. A call in `Update` is
removed or counted, since each one captures a stack trace.
