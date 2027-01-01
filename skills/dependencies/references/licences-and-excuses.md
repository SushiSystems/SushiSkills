# Dependencies: licence table and excuses

Read this when a licence question comes up, or when you catch yourself using one of the excuses
below. The other rules are in
`../SKILL.md`.

## Licences

| Licence | Decision |
| --- | --- |
| MIT, BSD, Apache-2.0, Zlib, ISC, Unicode-3.0, public domain | Accepted |
| A repository of the same organisation, under its own licence | Accepted |
| LGPL | Only linked dynamically, and only after asking |
| GPL, AGPL, SSPL | Rejected |
| Third-party non-commercial, source-available, field-of-use limits | Rejected |
| A vendor SDK that ships in the product and requires marks, notices to the vendor, or restricts redistribution | Rejected |
| A vendor SDK or asset only the build or the owner's machine needs, such as a device toolkit | The owner decides per package; `NOTICE.md` says what a user must install |

## Excuses

Each quoted sentence is an excuse for breaking a rule of `../SKILL.md`; the answer follows it.

- "It is header-only, so it is not really a dependency." → it is.
- "The licence is probably MIT." → read it in the source.
- "It is simpler to expose its type in our header." → rule 2 of "Wiring".
- "I know this package." → look it up; a remembered name may not exist or may be another's.
