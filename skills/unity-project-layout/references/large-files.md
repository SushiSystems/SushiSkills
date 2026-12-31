# Large files

Read this when adding a file above 10 MB, or a source file the build does not need, to a Unity
repository.

| Rule | Detail |
| --- | --- |
| Where | At its normal place, beside the thing it belongs to |
| Git | Git LFS, by a pattern in `.gitattributes`: `*.psd filter=lfs diff=lfs merge=lfs -text` |
| `.meta` | Tracked by plain git, always, since it holds the GUID every reference uses |
| Not imported | A source file the build does not need is in a `Source~/` folder beside the asset; Unity skips a folder ending in `~` |
| Pattern first | The pattern is committed before the first file of its kind; a file committed before it stays in the history of plain git |
| Text assets | Scenes, prefabs and `.asset` files stay in plain git, so they can be merged and read |
