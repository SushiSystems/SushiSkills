# Logging: settings, sinks and hosts

Read this when you set a level from the environment or in code, write or replace a sink, or connect the
logger to a host's own logging system. The rules are in `../SKILL.md`.

## Setting the level

Each project's `<PREFIX>_LOG_LEVEL` sets the levels of that project's categories at the first
log call, and touches no other project's. It takes a level for all of them, then any number of
`module=level` pairs, in any case:

```
AC_LOG_LEVEL=off
BX_LOG_LEVEL=warn,autograd=trace
```

These two lines turn off all records of one project and, in the same process, show every record of
the `autograd` module of another project. A
value the logger cannot read is reported once on stderr, and that project's levels stay at
`WARN`. A level set in code before the first log call wins over the environment.

## Record

One line holds the local time to the millisecond, the level, the project and module of the category, the
thread, the file and line of the call, and the message:

```
[12:04:31.207] [WARN] [acme.memory] [t3] [usm_allocator.cpp:88] share refused for 64 MiB on device 1; falling back to a host copy
```

The thread is a small number the logger gives each thread on its first record, so one thread's records
can be followed through the log. The sink receives every field apart, so a program can send one
project's records to their own file and a host can file each field where its own logging system keeps it.

## Sink

| Rule | Detail |
| --- | --- |
| Default | One write per record, flushed |
| Thread | Applications deliver from one logger thread. Tests switch to synchronous delivery, which first waits for the queue, so records arrive in order |
| Queue | Bounded. A record that finds it full is dropped and counted, and the next record delivered is preceded by a `WARN` naming how many were dropped |
| Failure | A sink that throws loses nothing: the logger writes the exception and the record to stderr |
| `FATAL` | Delivered on the calling thread after the queue is drained, then flushed, before the process ends |
| Exit | A call is valid during static initialisation and process exit. Once the logger has stopped its thread, the calling thread delivers the record. A process ended without its exit handlers loses its queue |

## Using another logging system in the same process

A process can hold a logging system besides the logger: the host's own, as in a game engine or a
program with a logging library, or a plug-in's private copy of the logger. The program connects them at
start-up, before the first log call, through the sink, so that one of them writes every record.

| Host | Connection |
| --- | --- |
| Its own logging system, in the logger's language | It sets the logger's sink to one that hands each record to its system |
| Its own logging system, in another language | The same, through the logger's C interface |
| A host that wants its records in the logger's stream | It writes them through the logger's forwarding sink |
| A plug-in with a private logger | The plug-in sets its sink to the host's, as either row above |

A sink that belongs to a host is delivered on the calling thread, so the host sees records in
the order they were made.
