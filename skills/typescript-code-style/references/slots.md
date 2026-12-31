# TypeScript: the eight slots

What the doctrine leaves to the language. Read the slot your step touches; the rules of the code
itself are in `../SKILL.md`.

## Layout

```
modules/<tier>/<module>/
    README.md
    package.json          name: @<organisation>/<module>
    tsconfig.json         extends the one at the root
    source/
        index.ts          re-exports the public surface, nothing else
        <name>.ts
tests/<tier>/<module>/<name>.test.ts
```

One module has `source/` and `tests/` at the root. A framework that fixes its own folders, such as
`app/`, keeps them inside the application that uses it.

## Style

Prettier or Biome formats and ESLint with `typescript-eslint`, or Biome, lints; the check command runs
both. The linter holds at least `no-floating-promises`, `no-explicit-any` and `no-non-null-assertion`.

| Kind | Example |
| --- | --- |
| File | `asset_registry.ts` |
| Package | `@acme/asset-registry` |
| Class, type | `AssetRegistry`, `LookupResult` |
| Enum member | `LookupStatus.Unknown` |
| Function, method | `findOversized`, `evictOldest` |
| Variable, parameter | `sampleRate` |
| Private member | `records_` |
| Constant, the logger too | `MAX_ASSETS`, `LOGGER` |
| Component (JSX) | `AssetList` in `asset_list.tsx` |

```ts
export enum LookupStatus {
    Ok,
    Unknown,
}

export type LookupResult =
    | { readonly status: LookupStatus.Ok; readonly record: AssetRecord }
    | { readonly status: LookupStatus.Unknown };

export class AssetRegistry {
    private readonly records_ = new Map<AssetID, AssetRecord>();

    public constructor(private readonly capacity_: number = MAX_ASSETS) {}

    public add(record: AssetRecord): void {
        if (!this.records_.has(record.id) && this.records_.size >= this.capacity_) {
            this.evictOldest();
        }
        this.records_.set(record.id, record);
    }

    public find(id: AssetID): LookupResult {
        const record = this.records_.get(id);
        return record === undefined
            ? { status: LookupStatus.Unknown }
            : { status: LookupStatus.Ok, record };
    }

    private evictOldest(): void {
        const oldest = this.records_.keys().next();
        if (!oldest.done) {
            this.records_.delete(oldest.value);
        }
    }
}
```

## Comments

The file opens with the licence box and the `@file` block of `source-comments`. A name carries TSDoc: one
summary sentence starting with its verb, `@param name -` and `@returns` only where they state a rule, and
no types, which the signature holds.

## Public surface

What `source/index.ts` exports, and what `exports` in `package.json` opens. A deprecated name carries
`@deprecated use <replacement>`, which the editor and the linter show.

## Version source

`version` in the root `package.json`.

## Paths and exports

A file path goes through `node:path`, a location beside the module through `new URL("...",
import.meta.url)`. An import is spelled in the case the file has, since one of the two systems does not
care.

## Testing

`vitest`. A promise of `source/<area>/<name>.ts` is tested in `tests/<area>/<name>.test.ts`, the name the
runner finds without configuration. The `describe` block opens with the size and names the unit, and `it`
states the promise; the configuration sets the timeout from the prefix. `index.ts` has no test file. Rows are `it.each`.

```ts
describe("small: AssetRegistry", () => {
    it("evicts the oldest record when full", () => {
```

Tests run in parallel workers. A `small` test opens no file and starts no process.

## Logging

One module-level `LOGGER` per module, taken from the project's logger for the module's category; the
values are arguments, never a template string:

```ts
const LOGGER = createLogger("assets");

LOGGER.warn("asset rejected", { asset: record.id, bytes: record.bytes, limit: MAX_BYTES });
```
