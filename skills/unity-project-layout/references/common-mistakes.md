# Common mistakes

Read this when reviewing a Unity tree, or when a file under `Assets/` seems to have no obvious
location.

| Mistake | Fix |
| --- | --- |
| `Scripts/`, `Managers/`, `Utils/` | Name the responsibility; each part goes to the feature that owns it or to `Core` |
| `Prefabs/`, `Materials/`, `Textures/` at the top | Put the asset with the thing it belongs to |
| `(Obsolete)` or `_Old` beside live code | `Legacy/`, with a backlog entry for its deletion |
| A feature that imports another feature's namespace | Declare the contract in `Core` and wire it in `App` |
| A vendored pack edited in place, or named by a feature | Leave `ThirdParty/` untouched; wrap it in `Integrations/<Vendor>/` |
| An `Editor` assembly without `includePlatforms` | Name the Editor platform; the folder alone does nothing inside an assembly |
| `target?.Hit()` on a Unity object | `if (target != null)`; `?.` does not see a destroyed object |
| A large file kept out of git | Git LFS; a clone without it opens with missing references |
