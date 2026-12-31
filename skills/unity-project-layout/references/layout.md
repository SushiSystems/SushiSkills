# Unity layout: trees, tables and naming in full

Trees, tables and examples for the rules in `../SKILL.md`. Read this when creating a folder, an
assembly, a test or a name.

## The root

```
README.md  LICENSE  NOTICE.md  AGENTS.md  CLAUDE.md  .gitignore  .gitattributes  .editorconfig
docs/  tools/
Packages/  ProjectSettings/
Assets/
```

`Packages/`, `ProjectSettings/` and `Assets/` are Unity's. The generated files are solution and
project files, `Library/`, `Logs/`, `obj/`, `UserSettings/` and build output.

## Under `Assets/`

```
Assets/
    <Product>/                  everything the company wrote
        App/                    composition root: bootstrap code, scenes, game-owned settings
        Core/                   kernel and contracts; references no feature
        Features/<Feature>/     one responsibility per folder
        Integrations/<Vendor>/  the one place that names a vendor package
        Content/<Kind>/<Name>/  data and art, no code
        Legacy/                 code scheduled for deletion; add no new code
        Tests/                  the mirror of everything above that holds code
    ThirdParty/<Vendor>/        vendored packs, outside this discipline
```

The exceptions under `Assets/`: a Unity special folder that a package refuses to find anywhere
else (`Resources/`, `Plugins/`, `StreamingAssets/`, `Gizmos/`), and a vendored pack whose code
hard-codes its own `Assets/<Vendor>/` path.

## A feature

```
Features/<Feature>/
    README.md
    Simulation/   rules; runs headless
    View/         what the player sees and touches
    Editor/       editor tooling
    Prefabs/      assets only this feature's code uses
```

The assemblies are `<Company>.<Product>.<Feature>.Simulation`, `.View` and `.Editor`.

| Assembly | May reference |
| --- | --- |
| `Core` | Nothing of ours |
| `<Feature>.Simulation` | `Core` |
| `<Feature>.View` | `Core`, its own `Simulation` |
| `<Feature>.Editor` | `Core`, its own `Simulation` and `View` |
| `Integrations.<Vendor>` | `Core` and that vendor's assemblies |
| `App` | Everything; the only assembly that references two features |

Removing a feature means deleting its folder and its registration line in `App`.

An `Editor` assembly's definition says so itself:

```json
{
    "name": "Acme.MobileRts.Ballistics.Editor",
    "rootNamespace": "Acme.MobileRts.Ballistics.Editing",
    "includePlatforms": ["Editor"]
}
```

An EditMode test assembly has the same platform line.

## Tests

The test shape check (conformance row C17) enforces the mirror of `Assets/<Product>/` in `Tests/`. The
test class is `<Name>Tests`, one per file. The rest is the `Testing` slot of [slots.md](slots.md).

## Content

A game character, vehicle, weapon or map folder, such as `Content/Vehicles/M1Abrams/`, holds its data asset, prefab, model, textures, materials and
sounds. `Models/`, `Textures/` and `ScriptableObjects/` are the folders that collect one file
type.

## Names

| Thing | Form | Example |
| --- | --- | --- |
| Folder under `Assets/` | `PascalCase`, no space, bracket or leading underscore | `Features/Ballistics` |
| C# file | `PascalCase`, one type per file, named after it | `ProjectileFlight.cs` |
| Test file | The unit's name and `Tests` | `ProjectileFlightTests.cs` |
| Namespace | Follows the folder, `.Editing` for `Editor/` | `Acme.MobileRts.Ballistics.View` |
| Asset | `PascalCase` | `M1Abrams.prefab` |
| Scene | `PascalCase` | `Match.unity` |
| Unity special folder | Unity's exact spelling | `Editor`, `Resources` |
| Document under `docs/` | `UPPER_SNAKE_CASE.md` | `REPOSITORY_LAYOUT.md` |
| Module README | `README.md` | `Features/Recon/README.md` |

## Moving files

Move a file with its `.meta`, a folder with its `.meta`, one `git mv` each; scenes
and prefabs saved as text first.

Scenes and prefabs are saved as text with the `Force Text` setting.
