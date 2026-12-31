# Why the doctrine holds

Read this to know why a rule in `../SKILL.md` holds. A purpose explains a rule and never grants
an exception to it.

## The whole doctrine

Every rule exists because its absence made a repository more expensive to change. Maintenance
cost is the thing being minimised. One discipline for every repository also means that a person or an
agent who has worked in one finds the same layout and rules in the next.

## Work: the smallest change

Code written by an agent is longer than the same change by a person, mostly in tests, layers and pages
nobody asked for, and each extra line is read and kept true for years. The smallest change is small in
scope, never in care: inside it the shape is the best one the skills give.

## Boundary 1: SOLID

The five letters hold everywhere, and two of them say where they bite. A set of kinds that grows gets a
type per kind; a value that never varies gets no interface. An interface stands where the code meets
input, output or another module, because there a test needs a substitute and the other side changes on its
own schedule. A loop over elements lies inside such a seam and calls nothing through it.

## Boundary 2: honesty

A breach elsewhere is reported and left, because a change that also rewrites what it did not need to touch
cannot be reviewed.

## Boundary 4: maintainability before performance

Engineer it once carefully; run it a thousand times cheaply. A wasted cycle is a real cost, in
money and in energy; a hack that saves one is a larger one.

## Boundary 6: skills over existing code

A repository shows that something exists and not whether it was meant. An agent that copies what it
finds makes the next agent's evidence worse. A reason for a shape has to hold if the existing code did
not exist.

## Default 1: add a kind without editing existing code

A new kind then adds a file and edits none. A switch over kinds is the code every new kind must
edit: a new checker rule added through such a switch would change the switch, while a checker with a rule table adds a `rule_<what>` function and one row.

In the "not when" case, a closed and small set such as the states of one machine or a
`std::variant` visited in one place, a switch is clearer and faster, and an interface with a
factory around it is a cost with no return.

## Default 2: run everything through the CLI

Only the CLI sets up the runtime search path, so a binary launched any other way fails to find
its DLLs or shared objects. The language skills name the tools behind the CLI.

## Default 3: act on the known step

Precision comes from the check that follows an action, which a test, a hook or CI supplies.
Waiting before the action adds hours and no information. A failing check is read, fixed and run again at
once, the narrowest first, and the run it replaces is cancelled. An owner who does not answer stops one
step, never the whole task.
