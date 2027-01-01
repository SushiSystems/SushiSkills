---
name: unity-project-layout
description: Use when creating or reorganising a Unity project repository, adding a folder, assembly, scene, prefab or test under Assets/, wrapping a vendor package, adding a large asset, or writing or naming C# in a repository.
---

# Unity repositories

Follows `repository-layout`; only the tree and the names differ. Before a folder or an assembly:
[layout](references/layout.md). Before C# code, a test or a log call: [slots](references/slots.md).
Also [rationale](references/rationale.md) and [common-mistakes](references/common-mistakes.md).

## The tree

- Root: `README.md LICENSE NOTICE.md AGENTS.md CLAUDE.md .gitignore .gitattributes .editorconfig docs/
  tools/ Packages/ ProjectSettings/ Assets/`; generated files ignored.
- `Assets/<Product>/`: `App/`, `Core/`, `Features/<Feature>/`, `Integrations/<Vendor>/`,
  `Content/<Kind>/<Name>/` (no code), `Legacy/` (code to delete; add none), `Tests/`. Beside it
  `ThirdParty/<Vendor>/`. No other folder under `Assets/`, except a Unity special folder or vendored pack
  that must be there, named in the layout document.
- A feature: `README.md` plus the folders with content: `Simulation/`, `View/`, `Editor/`, `Prefabs/`.
  Each code folder has an assembly `<Company>.<Product>.<Feature>.<Folder>`.
- References: `Core` none of ours; `Simulation` `Core`; `View` `Core`, own `Simulation`; `Editor` those;
  an integration `Core` and its vendor; `App` all. A feature never references another; they communicate
  through an interface, event or command in `Core`. `Simulation` references no UI, camera, input or
  audio type. A feature is its folder plus one `App` line.
- A vendor package, from `ThirdParty/` or `Packages/`, is reached only by `Integrations/<Vendor>/`, which
  implements an interface of `Core`; `App` wires it. Replacing the vendor changes that folder and one
  line of `App`.
- An `Editor` assembly and an EditMode test assembly include the Editor platform only. The folder's name
  does not do it: inside an assembly Unity gives `Editor/` no meaning, so without the setting its code
  enters the player build. Their namespace ends in `.Editing`, since one ending in `.Editor` hides the
  class `UnityEditor.Editor`.
- Content: one game character, vehicle, weapon or map is one folder with all its assets; a folder per
  file type is a defect. A feature's own asset is in its `Prefabs/`.
- A file above 10 MB is tracked by Git LFS at its normal place, its `.meta` by plain git
  ([large-files](references/large-files.md)).
- Acronyms, one rule in every language: capitals in `PascalCase` and `camelCase` (`BodyID`,
  `HTTPServer`, never `BodyId`), lower case in `snake_case` and at the start of a `camelCase` name
  (`body_id`, `httpClient`). A mixed-case term keeps its spelling (`IPv4`, `IoT`).
- Names: `PascalCase` folders, C# files (one type each), assets, scenes; Unity special folders keep
  Unity's spelling; docs `UPPER_SNAKE_CASE.md`. Moving files: [layout](references/layout.md).

## C#

- A destroyed Unity object is not `null` to C#: test it with `==`, never with `is null`, `?.` or `??`.
- Whoever subscribes to an event unsubscribes: `OnEnable` with `OnDisable`, a constructor with `Dispose`. A
  static event is cleared when play starts, since domain reload may be off.
- Native memory (`NativeArray`, `ComputeBuffer`, `RenderTexture`) has one owner that disposes of it, after
  the job that uses it has completed.
- No `async void` outside a Unity message: its exception reaches nobody. A task takes the object's
  cancellation token and is awaited or handed to an owner that handles its failure.
- Errors: an expected failure is a returned status; an exception is caught at the assembly's boundary and
  never swallowed. `Simulation` throws only on a broken precondition.
- Numbers: `float` holds whole numbers to 2^24, so time and counters that grow are `double` or integers.
  Integer overflow is silent outside `checked`. Floats are compared with a tolerance.
- No allocation, `Find` or `GetComponent` in `Update`; the reference is taken once.
