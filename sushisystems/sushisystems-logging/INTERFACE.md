# Logger interface

SushiLog offers this interface, in namespace `SushiLog`, as the one logger of every Sushi
library. The `logging` skill holds the rules and `SKILL.md` beside this page says who fills its roles; this page holds the types and what each call does.

## Values

```cpp
enum class LogLevel : std::uint8_t
{
    Trace = 0,
    Debug = 1,
    Info = 2,
    Warn = 3,
    Error = 4,
    Fatal = 5,
    Off = 6
};

class LogProject final
{
    public:
        constexpr LogProject(std::string_view name, std::string_view level_variable) noexcept;
        constexpr std::string_view name() const noexcept;
        constexpr std::string_view level_variable() const noexcept;
};

class LogCategory final
{
    public:
        constexpr LogCategory(LogProject project, std::string_view module) noexcept;
        constexpr LogProject project() const noexcept;
        constexpr std::string_view module() const noexcept;
};

constexpr LogCategory make_log_category(LogProject project, std::string_view module) noexcept;
```

Source: not compiled

The numbers of `LogLevel` are part of the C interface below and never change. A project and a
category hold views of string literals, so both are `constexpr` and live for the whole process.

## ABI version

```cpp
inline constexpr std::uint32_t K_ABI_VERSION = 1;
std::uint32_t abi_version() noexcept;
```

Source: not compiled

`K_ABI_VERSION` is the version a front was compiled against; `abi_version()` is the one the
loaded library holds. A front compares the two on its first call and, when they differ, writes
one line on stderr naming its project, both versions and the library's path, then terminates,
so a process never runs on a SushiLog whose layout it does not know. The number increases on every
change to a type or a call of this page, and never otherwise.

## Record

```cpp
struct LogRecord
{
    LogLevel level;
    std::string_view project;
    std::string_view module;
    std::string_view file;
    std::uint32_t line;
    std::uint32_t thread;
    std::int64_t time_ns;
    std::string_view message;
    std::string_view text;
};
```

Source: not compiled

| Field | Holds |
| --- | --- |
| `file`, `line` | The call site; `file` is the file name without its folders |
| `thread` | The sending logger's number for the calling thread |
| `time_ns` | System clock time of the call, in nanoseconds since the Unix epoch |
| `message` | The formatted message alone |
| `text` | The whole line of "Record" in the `logging` skill |

Every view is valid only during the sink call.

## Calls

| Call | Does |
| --- | --- |
| `void set_log_level(LogProject, LogLevel)` | Sets every category of one project |
| `LogLevel log_level(LogProject)` | Returns the level of a project's categories that no module setting overrides |
| `void set_log_level(LogCategory, LogLevel)` | Sets one category |
| `LogLevel log_level(LogCategory)` | Returns one category's level |
| `using LogSink = Delegate<void(const LogRecord&), 48>` | The callable that receives each record |
| `void set_log_sink(LogSink)` | Replaces the sink; an empty sink restores stderr |
| `bool exchange_log_sink(LogSink&)` | Swaps the sink in and hands the old one back; false, changing nothing, from inside a sink |
| `void set_log_synchronous(bool)` | `true` waits for the queue, then delivers each record on the calling thread |
| `bool log_synchronous()` | Returns whether each record reaches the sink before its log call returns |
| `void shut_down_logging() noexcept` | Stops the logger's thread and delivers the queue before it returns, waiting at most 2 s for the lock and 2 s for the thread; a later record is delivered on its calling thread. A host calls it last in `main()` |
| `LogSink log_forward_sink()` | Returns a sink that enters another logger's record into this logger's queue |
| `void log_at(LogLevel, LogCategory, const char* file, int line, std::string_view message)` | Writes one record at the given call site past both level gates, for a handler that reports a failure elsewhere, such as an assertion |
| `using LogExecutor = Delegate<void(LogTask), 32>` | Runs the delivery of records in place of the logger's own thread |
| `void set_log_executor(LogExecutor)` | Hands delivery to the executor; an empty one restores the logger's thread. FATAL, synchronous mode and exit still deliver on the calling thread |

A test controls delivery and time without a thread or a clock of its own:
`ManualLogExecutor` (`SushiLog/log/log_manual.hpp`) holds each delivery task until `run_pending()`,
`ScopedLogExecutor` (`SushiLog/log/log_executor.hpp`) installs one for a scope, and `ManualLogClock`
gives records the time a test advances.

A test reads records through `LogCapture` (`SushiLog/log/log_capture.hpp`): while it lives, every
record reaches its in-memory `LogRecorder` before the log call returns, and on exit it restores the
sink and the mode it found. It is the scoped sink a `small` test may install, as `testing` allows.

A project's level variable is read the first time one of its categories is used.

A level call for a project or a category adds it when it is new, reading the project's variable
first. A host can therefore set a project's level before anything of the project has logged and
without knowing a category name; every category of the project starts at that level.

## Forwarding

A record entering through `log_forward_sink()` passes no level gate of the receiver, because the
sender has already applied its own. The receiver keeps `time_ns`, ignores the sender's `thread`
and `text`, numbers the calling thread and writes the line itself, and queues the record as if
the call had been made to it.

A plug-in that links SushiLog's static target sends its records to the host's SushiLog through the C
interface, because a `LogSink` does not cross a library boundary: the host hands the plug-in
`sl_forward_record`, and the plug-in makes it its sink at start-up.

```cpp
sl_set_log_synchronous(1);
sl_set_log_sink(host_forward_record, host_user);
```

Source: not compiled

The receiver is never destroyed, so a sender may forward during process exit.

## Compile-time ceiling

A front computes the ceiling of "Two gates" in the `logging` skill in its own translation unit, from
`NDEBUG` and its `<PREFIX>_ENABLE_LOGGING`, through a function with internal linkage
(`static constexpr`). An `inline` function whose body reads `NDEBUG` would differ between
translation units and break the one-definition rule.

## Linking both targets

SushiLog exports functions only, never data, and keeps it so. A consumer whose one set of objects
reaches both the shared library and a plug-in linked to the static target compiles them with
`SUSHILOG_STATIC`: no declaration then carries an import decoration, the plug-in resolves each
call in the static target, and every other program resolves it through the shared library's
import thunks.

## C interface

A host outside C++, or a plug-in with a private SushiLog, connects to the host's SushiLog
through these C calls.

```c
typedef struct SushiLogRecord
{
    uint32_t size;
    uint8_t level;
    const char* project;  size_t project_size;
    const char* module;   size_t module_size;
    const char* file;     size_t file_size;
    uint32_t line;
    uint32_t thread;
    int64_t time_ns;
    const char* message;  size_t message_size;
    const char* text;     size_t text_size;
} SushiLogRecord;

typedef void (*SushiLogSinkFunction)(const SushiLogRecord* record, void* user);

void sl_set_log_sink(SushiLogSinkFunction function, void* user);
void sl_set_log_synchronous(int synchronous);
void sl_forward_record(const SushiLogRecord* record, void* user);
```

Source: not compiled

`sl_forward_record` is `log_forward_sink()` as a `SushiLogSinkFunction`; its `user` is unused.
`size` is `sizeof(SushiLogRecord)` of the logger that filled it; a later version only adds
fields at the end, and a host reads only the fields its own `size` covers. Strings are not
NUL-terminated. A null `function` restores stderr. The function must not throw or unwind into
the logger.
