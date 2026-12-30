:orphan:

########################################
 Upcoming Release |NUITKA_VERSION_NEXT|
########################################

.. include:: ../changelog/changes-hub.inc

This document outlines the changes for the upcoming **Nuitka**
|NUITKA_VERSION_NEXT| release, serving as a draft changelog. It also
includes details on hot-fixes applied to the current stable release,
|NUITKA_VERSION|.

It currently covers changes up to version **4.5rc9**.

**************************************************
 **Nuitka** Release |NUITKA_VERSION_NEXT| (Draft)
**************************************************

.. note::

   These are the draft release notes for the upcoming **Nuitka**
   |NUITKA_VERSION_NEXT| release. A primary goal for this version is
   initial support for ``ctypes`` based direct calls of C code, along
   with further Python 3.15 and 3.16 support and optimization work.
   Development is ongoing, and this documentation might lag slightly
   behind the latest code changes.

.. contents:: Table of Contents
   :depth: 1
   :local:
   :class: page-toc

Bug Fixes
=========

-  Fix, generated code for unpacking and the ``importlib`` import
   fallback used incorrect or missing temporary names for cleanup, so
   error paths could keep iterator and imported module references alive.
   The correct temporaries are now registered and released. (Fixed in
   4.4.1 already.)

-  Fix, when unraisable exception output was disabled with
   ``--python-flag=no_unraisable``, the unraisable exception helpers
   suppressed the output without clearing the pending exception, so code
   paths that report an unraisable error and continue could observe the
   stale exception later. The helpers now receive the thread state and
   clear the exception when output is disabled. (Fixed in 4.4.1
   already.)

-  **Python 3.14+:** Fix, functions used only from Python-source backed
   ``__annotate__`` functions, e.g. lambdas used as annotation values,
   were still compiled to C, and a fallback of an annotate function to C
   did not make all required functions available again. Functions used
   only from Python source are now skipped in C code generation unless
   any annotate function in the module falls back to C, and all annotate
   functions are validated before code generation so a fallback clears
   that skip for the entire module. (Fixed in 4.4.1 already.)

-  **Python 3.15:** Fix, extension modules loaded by the meta path based
   loader were registered in ``sys.modules`` only after their body was
   executed, so an extension module that imported itself or looked
   itself up in ``sys.modules`` during initialization could not find its
   entry. The module is now registered before execution and removed
   again if execution fails. (Fixed in 4.4.1 already.)

-  **macOS:** Fix, debug symbol stripping used the linker's ``-s`` flag,
   which removes the entire Mach-O symbol table and breaks dynamic
   symbol lookup. Debug and non-global symbols are now stripped
   separately with ``-Wl,-S`` and ``-Wl,-x``, keeping global symbols
   available to the dynamic loader. (Fixed in 4.4.1 already.)

-  **Compatibility:** Fix, the arguments of ``dict()``,
   ``dict.fromkeys()``, and ``frozendict()`` were not marked as having
   their content escape, so mutating a constant dictionary through the
   new container could invalidate compile-time decisions already made
   for the original dictionary. The content escape is now propagated to
   the arguments. (Fixed in 4.4.1 already.)

   .. code:: python

      def mutate():
          d = {"a": 1}
          alias = dict(inner=d)
          alias["inner"]["b"] = 2
          return "b" in d


      print(mutate())
      # 4.4: False (bug), 4.4.1: True (correct)

-  **Python 2.6:** Fix, the inline ordered dictionary used there had
   broken ``pop()``, ``popitem()``, and ``__setstate__()`` methods.
   ``pop()`` now removes the key from the ordering list and raises
   ``KeyError`` or returns its default when the key is missing,
   ``popitem()`` takes no key argument, pops the last key, and raises
   ``KeyError`` when empty, and ``__setstate__()`` updates the instance
   instead of the passed state dictionary. (Fixed in 4.4.2 already.)

-  **Python3:** Fix, before Python 3.12, contractions are separate
   functions whose first argument is the outermost iterator, so
   zero-argument ``super()`` did not use that iterator as its object
   argument. The contraction iterator is now used as the object argument
   like CPython, and unused closure variables are only removed once
   module scopes are complete, avoiding a ``KeyError`` during
   optimization when ``__class__`` usages were not traced yet. (Fixed in
   4.4.2 already.)

-  **Standalone:** Fix, ``patchelf`` could report ``symbol table refers
   to a non-existent section, skipping`` for valid binaries, which was
   treated as fatal error output and aborted RPATH modifications. The
   message is now ignored like other non-error output. (Fixed in 4.4.2
   already.)

-  **Windows:** Fix, with the console disabled, the ``NUL`` files opened
   for ``sys.stdout`` and ``sys.stderr`` had their C runtime file
   descriptor numbers stored as Win32 standard handles. Child processes
   inheriting them received an unrelated kernel object or nothing, which
   could make ``subprocess`` launches fail. The handle is now obtained
   with ``_get_osfhandle()`` before ``SetStdHandle()`` is called. (Fixed
   in 4.4.2 already.)

-  **Python3:** Fix, in 4.4.2, zero-argument ``super()`` in the
   outermost iterable of a contraction was treated as if it were inside
   the contraction body and used the contraction iterator as its object
   argument, although CPython evaluates that iterable in the enclosing
   scope. The enclosing scope is now used while the iterator variable is
   being assigned, so cases like ``[x for x in super().items()]`` and
   generator expressions match CPython again, while ``super()`` inside
   the contraction body still uses the iterator. (Fixed in 4.4.3
   already.)

-  **macOS:** Fix, stripping shared libraries that were already
   stripped, as common with pre-stripped third-party libraries, produced
   ``input object file already stripped`` and was treated as fatal error
   output that aborted the build. The warning is now ignored when
   filtering ``strip`` output. (Fixed in 4.4.3 already.)

-  **Profiling:** Fix, ``PerfCounters`` closed its file descriptors only
   when ``getValues()`` was called, so timer reports that never read
   them kept them open, and code generation requested its counters
   before the timer had stopped. Counter groups are now stopped, read,
   and closed together with values retained for later reporting, and
   timer reports that do not need counters, e.g. plugin timing, skip
   creating them. (Fixed in 4.4.3 already.)

-  Fix, cached binary filename and directory helpers returned borrowed
   references in some paths while callers expected owned references, and
   temporary path objects were not released during runtime
   initialization and executable setup. The helpers now consistently
   return new references, release their temporaries, manage package
   resource runtime directory temporaries, and use ``Py_SETREF`` when
   stripping standalone containing directories. (Fixed in 4.4.4
   already.)

-  Fix, ordering comparisons of lists could crash when an element
   comparison modified or shortened one of the lists, since the helpers
   relied on a separate flag and reused element pointers across user
   code. The helpers now check the loop index against the current list
   sizes and hold references to the compared elements, matching CPython.

-  Fix, runtime profiling startup leaked the ``site`` import result on
   success and left an error state when the import failed, and the
   ``vmprof`` enable and disable calls leaked their function, argument,
   and result references. These references are now released and a
   missing ``site`` module is ignored.

-  Fix, the resource reader for compiled packages did not handle
   ``os.PathLike`` children in ``joinpath`` and ``__truediv__``,
   returned subclasses instead of exact strings for ``name`` and path
   properties, and computed ``suffix`` and ``stem`` incorrectly for
   leading or trailing dots. It now uses ``os.fspath``, converts to
   exact strings, follows ``pathlib`` semantics, returns
   ``NotImplemented`` for foreign types, and propagates path errors.

-  Fix, generated error exits emitted assertions after releasing the
   temporaries they inspected, which could inspect freed values in debug
   builds, and normal and deferred release names were collected
   inconsistently. Assertions are now emitted before releases, and both
   kinds are collected in one pass while deferred releases remain on the
   non-error path.

-  Fix, ``copyStringSafeN`` rejected copying exactly ``buffer_size - 1``
   characters, aborting on valid input that filled the buffer before the
   terminating NUL. It now allows the full capacity, stops at the source
   NUL, and uses overlap-safe copies in the safe string helpers.

-  Fix, resolving a binary path crashed with a null pointer when
   ``PATH`` was unset, since the missing value was passed to ``strdup``.
   An unset ``PATH`` is now treated as an empty search list, so the
   normal could-not-resolve error is reported instead.

-  Fix, truth value checks on ``dict`` and ``set`` displays could drop
   ``__hash__`` and ``__eq__`` side effects or fail to raise
   ``TypeError`` for unhashable keys, unlike CPython. Truth checks now
   preserve those side effects and errors; function defaults, lambda
   bodies, and short-circuit operands also keep their evaluation order
   during truth checks.

-  Fix, built-in star import handling leaked the item reference when
   rejecting a non-string name from ``__all__`` and when skipping a
   private name. The reference is now released in both cases.

-  Fix, path template expansion lacked bounds checks for unmatched ``}``
   characters, overlong variable names, and the terminating NUL in both
   wide and narrow helpers, which could overrun buffers. Expansion now
   rejects these cases.

-  Fix, discarded ``and`` and ``or`` results could lose nested side
   effects and exception order, and flattening ``ExpressionSideEffects``
   dropped nested expressions. Truth-capable temporaries are now used
   for void targets, and nested side effects are retained.

-  Fix, multi-pair dictionary displays on Python 3.5 and later inserted
   pairs as they were evaluated instead of evaluating all keys and
   values first like CPython, so hashing or a failing later pair could
   observe a partially built dictionary. All keys and values are now
   evaluated and staged first, with borrowed values protected and staged
   references released on errors.

-  Fix, set displays hashed and inserted elements as they were evaluated
   instead of evaluating all elements first like CPython. Elements are
   now staged before hashing, borrowed elements are protected against
   control-flow escapes, and staged temporaries are released on error.

-  Fix, exception normalization and
   ``SET_CURRENT_EXCEPTION_TYPE0_VALUE0`` and
   ``SET_CURRENT_EXCEPTION_TYPE0_VALUE1`` mishandled owned references,
   qualified type names, and null traceback pointers, risking reference
   errors during exception creation. Ownership and error clearing are
   now correct, and ``Nuitka_Err_NormalizeException`` accepts a null
   traceback output pointer.

-  Fix, zero-argument ``super()`` and ``eval()`` in list, set, dict, and
   generator contractions did not evaluate in the enclosing scope.
   Contractions now evaluate the outermost iterable in an enclosing
   outline body, builtin extractors receive the trace collection, and
   closure and frame handling were adjusted so ``super()``, ``eval()``,
   and free variables resolve like CPython.

-  Fix, class namespace lookups with fallback traced the class mapping
   and fallback in one pass, so value state could be lost, and locals
   dictionary variables were tracked as closure users, losing their raw
   object C type during cloning. Mapping and fallback are now traced in
   separate branches, locals dictionary variables stay out of closure
   user tracking, and locals dictionary access is modeled by its shape
   instead of always allowing an exception.

-  Fix, loops that used ``continue`` could skip the thread switch and
   signal check at the end of the loop body for a long time. The
   ``CONSIDER_THREADING`` check now runs at the loop start before the
   body, covering loops that never complete an iteration.

-  Fix, the callable and earlier arguments of direct calls could be
   released while later argument expressions were evaluated or during
   the call itself, when those expressions cleared the last reference.
   The callable and evaluated arguments are now promoted before later
   expressions, and the callable is promoted across the call.

-  Fix, size arithmetic for large list, tuple, dictionary, string, and
   in-place operations could overflow before allocation, producing
   incorrect sizes or memory corruption. Overflow checks now run before
   allocation and raise ``MemoryError`` or ``OverflowError`` like
   CPython.

-  Fix, clearing the current exception on Python before 3.12 released
   the exception before clearing the thread-state fields, so destructors
   could observe stale exception state. The fields are now cleared
   before releasing references, exception context access and chaining
   use critical sections and owned references, and user-created context
   cycles are traversed safely without allocation.

-  Fix, shared variable user tracking kept reverse links to function
   bodies after cloning, translation, inlining, or closure removal,
   keeping variables marked as shared or referencing stale scopes.
   Explicit user tracking now registers clones and outlines and removes
   links when variables change or finalize.

-  Fix, shared closure cells were not released on normal and exceptional
   exits when their trace had no value, so escaped closures could keep
   empty cells alive. Release statements now account for shared
   variables accessed outside their owner even when the trace is empty.

-  Fix, class body locals mappings exposed provided closure cells such
   as ``__class__`` as locals, so ``locals()`` synchronization could
   interfere with zero-argument ``super()``. Class locals mappings now
   expose only class dictionary variables.

-  Fix, a nested function using explicit ``super(ClassName, self)``
   inside a function that also used zero-argument ``super()`` created a
   second ``__class__`` closure variable instead of reusing the outer
   one. Existing ``__class__`` closure variables are now reused and
   registered with the function body.

-  Fix, compiled function objects did not clear their attribute
   references during garbage collection, so reference cycles involving
   function defaults, type parameters, annotations, annotate callables,
   or dictionaries were not broken. ``tp_clear`` now clears these
   attributes while preserving shared closure cells for surviving
   functions, and deallocation reuses the helper.

-  Fix, assigning or deleting readonly function attributes such as
   ``__closure__``, ``__globals__``, ``__builtins__``, ``func_closure``,
   and ``func_globals`` raised errors without preserving the active
   exception context. Readonly setters are now shared and raise through
   the context-preserving exception helper for both ``setattr()`` and
   ``delattr()``.

-  Fix, generator ``throw()`` validation, delegation, and reentry
   handling diverged from CPython. Throw argument validation is now
   shared, exception context is preserved for invalid throws, Python
   3.12+ original arguments are forwarded to delegates, Python 3.15
   early reentry checks apply, and delegated exits and tracebacks stay
   consistent across generator and coroutine throw paths.

-  Fix, coroutine and async generator delegation did not keep the
   delegate alive during ``throw`` attribute lookup, did not mark the
   owner executing around lookup, and allowed reentry during lookup on
   Python 3.15. Lookup now holds a delegate reference, sets the
   executing state as needed, rejects Python 3.15 reentry, and shares
   the awaitable throw-call helper.

-  Fix, recursion decisions could report the reason from the no-follow
   pattern match when a follow pattern matched, since both matches
   shared one reason variable, and inclusion warnings lacked a colon
   before the reason. Follow and no-follow reasons are now kept
   separate, inclusion warnings use ``due to:``, and plugin decision
   reasons are complete sentences ending in a period across the plugin
   API and standard plugins.

-  Fix, the ``ASYNC_AWAIT`` definition for the C++ compilation fallback
   used ``int`` for its ``await_kind`` parameter while the declaration
   uses ``Await_Kind``, so C++ builds rejected the mismatched signature.
   The parameter type now matches the declaration.

-  Fix, optimizing an invalid ``type()`` call with two arguments into a
   raised ``TypeError`` dropped the evaluation side effects of its
   arguments. The argument side effects are now preserved before the
   error is raised.

-  Fix, command batching measured command, environment, and argument
   sizes in characters, which underestimated the limit on POSIX for
   non-ASCII paths. Sizes now use filesystem-encoded byte counts on
   POSIX through the new ``getFilesystemEncodedSize`` helper, while
   Windows keeps character counts.

-  Fix, a zero-argument call to ``super()`` where ``super`` could
   resolve to a local or module variable still used the builtin
   ``super`` semantics and ignored the shadowing. Such calls are now
   dispatched at runtime between the builtin ``super`` types and
   arbitrary callables with CPython-compatible implicit ``__class__``
   and first-argument handling.

-  Fix, cached frames from compiled modules were reused by a new module
   object with a different globals dictionary, e.g. when a module was
   removed from ``sys.modules`` and executed again.
   ``Nuitka_FrameCache_Take`` now receives the current module dictionary
   and rejects a cached frame whose globals differ, checking
   ``f_globals`` before Python 3.11 and
   ``m_interpreter_frame.f_globals`` afterward.

-  Fix, uncached compiled frames were not released on normal return and
   exception exits because cleanup only called
   ``Nuitka_FrameCache_Return`` or ``Nuitka_FrameCache_DropCall`` for
   cached frames. Uncached frame identifiers now receive ``Py_DECREF()``
   on normal, return, and exception paths, while cached frames remain
   managed by the frame cache helpers.

-  Fix, builtin exception constructors such as ``OSError`` and Unicode
   codec errors that can invoke user code, e.g. through ``__index__``,
   or raise during creation were modeled as non-raising nodes, so
   argument side effects and exception exits could be missed by
   optimization. They are now classified in
   ``builtin_exception_constructor_raises`` and use the new
   ``ExpressionBuiltinMakeExceptionMayRaise`` node, with exception
   normalization and raising code updated, and every builtin exception
   name is now explicitly classified.

-  Fix, checking whether an exception class is a simple
   ``BaseException`` extension instantiated it without arguments through
   ``sys.getsizeof()``, which failed for exception types that require
   arguments, and recursively scanned base classes. The check now uses
   ``issubclass()`` and ``__basicsize__`` against ``BaseException``
   without instantiating it.

-  Fix, assignment, deletion, cloning, and ``dill`` restoration of the
   writable ``__module__`` attribute of compiled functions did not
   preserve its value independently of the owning module. The value is
   now stored in ``m_module_name``, preserved across clearing and
   ``dill`` restoration including older serialized function
   dictionaries, and accepted as an optional module name argument by the
   ``_create_compiled_function`` helper.

-  Fix, retry warning formatting failed when an ``OSError`` had a
   non-numeric ``errno``, and error messages containing percent signs
   could break interpolation. Non-integer ``errno`` values are now
   handled like other exceptions, ``errno.ETIMEDOUT`` and
   ``errno.EACCES`` replace hard-coded error numbers, and retry log
   messages use mapping-based formatting.

-  Fix, generated C code for big integer constants could emit invalid C
   long literals at boundary values and set the C long component of
   ``nuitka_ilong`` even when the value did not fit. Constants are now
   validated with ``isTargetValidCLongValue``, ``LONG_MIN`` is emitted
   when the negated value is not representable as a C long, and the C
   long component is only set when the constant fits, preserving big
   integer values. Boundary coverage was added to
   ``BigIntOperationsTest.py``.

-  Fix, empty ``importlib.metadata`` selectable-group expressions and
   the ``importlib_metadata`` backport generated a call with an empty
   dictionary instead of ``SelectableGroups()`` without arguments.
   Generated code is now shared between both modules, and
   ``SelectableGroups`` is called without arguments when no pairs are
   present.

-  Fix, hard import call nodes that remained unspecialized or failed to
   specialize did not record module usage attempts, so modules such as
   ``ctypes``, ``importlib.metadata``, ``importlib_metadata``, and
   ``importlib_resources`` could be omitted from compiled output.
   Generated hard import call nodes now track usage through
   ``makeHardModuleUsageAttempts``, package metadata and resource nodes
   include their usage attempts, and the backport distribution call node
   uses the correct base class.

-  Fix, parent-bound hard submodule imports such as ``import
   importlib.resources``, whose bound value differs from the full module
   name, were not considered to have side effects even though they
   populate ``sys.modules`` and bind attributes on the parent package.
   They are now marked as having side effects, and exception raisability
   is computed from allowed, guaranteed, and fromlist state instead of
   side effects. Hard submodule import coverage was added to
   ``ImportingTest.py``.

-  Fix, Nuitka project files starting with a UTF-8 BOM were not parsed
   for ``nuitka-project`` directives because the BOM remained on the
   first line. A leading BOM is now stripped from the first line before
   parsing option comments.

-  Fix, import optimization for dynamically registered hard modules
   could skip or replace parent module attributes that can change at run
   time. Trust and attribute lookup optimization is now skipped for
   dynamic hard modules, and fromlist submodule imports only bind the
   child onto its parent when the attribute is missing, matching
   CPython.

-  Fix, looking up a key in the ``sys.modules`` dictionary of a compiled
   program did not resolve internal compiled module loader entries by
   their runtime display name or loader-name alias unless an explicit
   entry existed. Internal module lookup through
   ``Nuitka_LookupSysModulesValue`` now checks display names and
   aliases, while ignoring non-string keys, NUL bytes, lone surrogates,
   and extension or internal entries that cannot be looked up this way.

-  **Python 2:** Fix, the ``builtins`` hard import helper was emitted
   for Python 2, which has ``__builtin__`` instead, and the registry
   used the name ``builtin``. The helper is now guarded for Python 3 and
   registered as ``builtins``.

-  **Python 2:** Fix, ``range()`` with a size beyond ``int`` used 32-bit
   loop counters and wrote into list allocation results without checking
   for ``NULL``. Loop counters now use ``Py_ssize_t`` or ``long`` as
   needed, and list allocation failures propagate instead.

-  **Python 2.6:** Fix, ``sysconfig`` was registered as a hard import on
   Python 2.6, where the module does not exist, causing its helper to
   fail. Its registration and C helper now start at Python 2.7.

-  **Python 2.6:** Fix, the ``importlib`` hard import helper was emitted
   on Python 2.6, where ``importlib`` is not available. Registration and
   the helper now require Python 2.7 or later.

-  **Python 3.6+:** Fix, class creation exposed ``__classdictcell__``
   and ``__classcell__`` inconsistently and did not validate the
   metaclass result against the class cell, so annotation scopes and
   custom class namespaces diverged from CPython. The class namespace is
   now exposed as a cell for annotation scopes, both cells are populated
   in CPython order before the metaclass call, and metaclass
   replacements are checked with CPython's error and exception context
   behavior.

-  **Python 3.8+:** Fix, the ``LOOKUP_VARS`` helper converted every
   failure from looking up ``__dict__`` into ``TypeError: vars()
   argument must have __dict__ attribute``, swallowing exceptions other
   than ``AttributeError``. On Python 3.8 and later only
   ``AttributeError`` is converted, and other exceptions propagate
   unchanged.

-  **Python 3.10+:** Fix, ``match`` statements with ``or`` patterns
   asserted when a branch performed its assignments in the pattern
   condition instead of having assignment statements of its own. Branch
   conditions without own assignments now contribute no statements,
   allowing condition assignments in ``or`` pattern branches.

-  **Python 3.11/3.12:** Fix, ``BaseExceptionGroup.split`` and
   ``subgroup`` rejected Nuitka compiled functions as predicates,
   because CPython checks for plain Python functions. Both methods are
   now patched on Python 3.11 and 3.12 to support compiled functions for
   functions, closures, methods, and callables while preserving error
   messages and subclass behavior.

-  **Python 3.11+:** Fix, generator, coroutine, and async generator
   state tracking used separate non-atomic running flags and did not
   expose CPython's suspended descriptors or Python 3.15 state
   attributes. States are now unified in atomic status fields, suspended
   descriptors are exposed on the versions that provide them, Python
   3.15 ``*_state`` descriptors and constants are added, and ``inspect``
   state patching is limited to Python before 3.15.

-  **Python 3.12/3.13:** Fix, type parameter variables were evaluated in
   the wrong scope for functions, aliases, generators, coroutines, and
   nested classes, and their identities could differ between
   annotations, ``__type_params__``, and default values. Type parameter
   definitions now evaluate in the enclosing scope and keep stable
   identities across all uses.

-  **Python 3.12/3.13:** Fix, type parameter variables were not resolved
   in the correct class, function, and annotation scopes, including
   nested aliases, defaults, and class keyword arguments, and
   ``__type_params__`` was assigned too late in class creation. Type
   parameter scopes now resolve names through the enclosing class
   namespace, annotation source locations are normalized and stripped of
   PEP 657 column spans, and unbound closure errors use code object free
   variable names.

-  **Python 3.12/3.13:** Fix, private-name mangling in generic class
   headers did not match CPython 3.12.0 through 3.12.3, and tuple bounds
   were treated as constraints when CPython's AST optimizer folded them
   to a constant. Mangling now follows gh-119311 for those patch
   versions, constant tuple bounds use CPython's optimizer including its
   size limits and failing operations, and ``type_param_mangling`` is
   preserved through tree XML round-trips.

-  **Python 3.12+:** Fix, deferred annotation scopes matched enclosing
   class bodies without traversing an annotation scope, and
   type-parameter scopes did not retain their owner name for nested code
   qualnames. Annotation scopes now use the correct class namespace
   boundary, the hidden ``.format`` parameter is positional-only and
   reused annotate helper code matches differing defaults, and local
   outlined variables are not treated as closure cells in Python-source
   functions.

-  **Python 3.12+:** Fix, the ``sys._getframemodulename`` replacement
   released the converted depth argument before using it, read the
   caller's argument again when delegating to the original function, and
   could decrement it inconsistently. The converted index is now kept
   alive until consumed, passed to the original function instead of
   reading the caller's argument again, and decremented after the call
   or on error and compiled-frame paths.

-  **Python 3.13+:** Fix, functions without local variables did not
   publish a frame type description and frame storage pointer, so
   ``FrameLocalsProxy`` did not work. Frames now publish an empty type
   description and storage pointer, including pass-through closures
   without locals or free variables, and the empty locals assertion
   allows for this case.

-  **Python 3.13+:** Fix, docstring indentation normalization did not
   match CPython. Single-line docstrings now expand tabs and strip
   leading spaces, while multiline docstrings are normalized through the
   host Python compiler to apply CPython's indentation handling, also
   shrinking the binary in the common case.

-  **Python 3.14+:** Fix, ``NotImplemented`` was treated as having a
   constant truth value on Python 3.14, where truth-testing it raises
   ``TypeError``. A dedicated reference node is now used for Python 3.14
   and later, and constant attribute truth folding avoids folding values
   without a truth value.

-  **Python 3.14+:** Fix, the ``ctypes._layout`` implicit import was
   applied on all Python versions, although the module only exists on
   Python 3.14 and later. The rule is now limited to Python 3.14 and
   higher.

-  **Python 3.14:** Fix, ``annotationlib.Format.FORWARDREF`` and
   ``Format.STRING`` did not evaluate correctly in compiled annotation
   and ``evaluate_*`` functions, and the hidden ``.format`` argument
   could collide with generated source names. FORWARDREF is now
   evaluated directly, STRING results from ``evaluate_*`` functions are
   converted through ``annotationlib.type_repr``, and the hidden
   ``.format`` parameter is kept positional-only and visible for
   introspection.

-  **Python 3.14:** Fix, C-backed ``__annotate__`` functions returned
   stored annotations unchanged for ``Format.STRING``, and compiled
   annotation functions on Python 3.14.0 were re-executed because
   ``annotationlib`` there lacks the fake-globals probe. STRING results
   are now converted through ``annotationlib.annotations_to_string`` for
   annotation functions, including C-backed functions and modules
   compiled on newer patch releases loaded on 3.14.0.

-  **Python 3.15:** Fix, the new top-level ``profiling`` standard
   library package was included automatically in standalone builds even
   when unused. It is now excluded from standard library auto-inclusion.

-  **Python 3.15:** Fix, generator expressions evaluated the outermost
   iterable before creating the generator object and passed its iterator
   as ``.0``, while CPython 3.15 passes the iterable as ``.0`` and
   creates the iterator inside the generator. The outermost iterable is
   now passed as ``.0`` for every generator expression and iterator
   creation happens in the generator body.

-  **Python 3.16:** Fix, the private opcode deoptimization table used by
   uncompiled generator integration still mapped the removed
   ``DELETE_DEREF`` opcode and lacked opcode 116 after the Python 3.16
   opcode changes. The table now follows the new opcode layout.

-  **Standalone:** Fix, platform-specific standard library support
   modules were auto-included on unrelated platforms, such as
   ``_osx_support`` on Linux or ``_android_support`` on desktop systems.
   They are now excluded unless targeting macOS/iOS, Android, or AIX as
   appropriate.

-  **Standalone:** Excluded the ``trace``, ``sysconfig``,
   ``_aix_support``, and ``_osx_support`` standard library modules from
   automatic inclusion, since they are only needed when explicitly used.

-  **Standalone:** Excluded the optional ``_datetime`` accelerator from
   standard library auto-inclusion, like ``_bisect`` and ``_heapq``,
   since ``datetime`` imports it when needed.

-  **Standalone:** Fix, ``patchelf`` 0.18.0 is known to corrupt some
   small ELF shared libraries and is now rejected for standalone RPATH
   changes. Nuitka tries an alternative or downloaded ``patchelf``, and
   warns when it must fall back to the system binary.

-  **Plugins:** Fix, plugin callback priority sorting only sorted a
   fixed list of known callback lists after activation, so newly added
   callback types could miss ordering, and comparing plugin callbacks
   did not unwrap ``__func__``. Plugins and callbacks are now inserted
   directly at their priority positions, and bound callback functions
   compare correctly.

-  **Plugins:** Fix, runtime information queries ran plugin setup code
   with normal standard output, so setup output could corrupt the marker
   protocol, and failed queries returning ``None`` were dereferenced by
   the DLL files plugin. Standard output is now redirected during setup
   and query results are written through the saved stdout handle, and
   the DLL files plugin handles a missing query result.

-  **Windows:** Fix, temporary path ``{RANDOM}`` values only mixed
   performance-counter and address values and now use ``RtlGenRandom``
   where available before falling back, with the MSVC build linking the
   required library.

-  **Windows:** Fix, environment restoration with Python 2 stored
   Unicode values in ``os.environ``, which ``subprocess`` rejects, and
   ``nt.putenv`` could overwrite the restored wide environment. Saved
   values are now converted to the ANSI code page for ``os.environ`` and
   the wide environment is restored after setting it, with removal
   happening before unsetting.

-  **Windows:** Fix, PE header checksums were left stale after adding
   manifest, icon, and version resources, or after appending a onefile
   payload, where the overlay invalidates the checksum and cannot be
   mapped for multi-GB files on 32-bit Windows. Checksums are now
   recalculated after resource changes and cleared after onefile payload
   appending.

-  **Windows:** Fix, crash and debug CRT dialog boxes could block
   unattended runs, especially in GUI or redirected builds. Error mode
   and CRT report settings are now configured when stderr is not a TTY
   or ``NUITKA_NO_CRASH_DIALOGS`` requests it, unless a debugger is
   attached or the variable is ``0``; suppression also covers the
   onefile bootstrap and test runners, with CRT report files refreshed
   after console redirection.

-  **Windows:** Fix, standard handle redirection to files could publish
   a closed temporary Win32 handle after ``_wfreopen`` or ``dup2`` and
   lost valid CRT descriptors when their Win32 handle slot was empty, so
   child processes could inherit invalid handles. The final CRT
   descriptor handle is now obtained with ``_get_osfhandle`` and marked
   inheritable before ``SetStdHandle``, redirected input is opened as an
   existing binary file, invalid handles abort, and the obsolete
   duplicate-and-close workaround was removed.

-  **Windows:** Fix, redirecting standard handles from Python file
   objects queried ``_get_osfhandle`` from the incorrect C runtime on
   MinGW and could lose active exceptions or publish invalid pseudo
   handles. MinGW builds now use ``msvcrt.get_osfhandle``, active
   exceptions are preserved around handle lookup, negative or
   overflowing file numbers are rejected, the cached ``msvcrt`` module
   is released, and null, ``INVALID_HANDLE_VALUE``, and ``-2`` pseudo
   handles are ignored when setting standard handles.

-  **Windows:** Fix, partially redirecting one standard stream could
   disturb unrelated Win32 standard handles because the CRT could
   overwrite or close aliased slots. Unrelated handles are now saved and
   restored around redirection, aliased handles are backed up with
   ``DuplicateHandle`` preserving inheritability, empty slots stay
   empty, and stale invalid handles are not republished.

-  **Windows:** Fix, MinGW64 GNU ld's ``(.rsrc) is too large``
   diagnostic was treated as fatal even though the link succeeds and
   Nuitka adds resources after linking. The diagnostic is now ignored.

-  **Windows:** Fix, PE checksum calculation used
   ``MapFileAndCheckSumA/W``, which converted filenames through the ANSI
   code page and failed for non-ASCII paths. It now opens the file, maps
   it with ``CreateFileMappingW``, and calls ``CheckSumMappedFile`` on
   the mapping, checks empty or oversized files and mapping or checksum
   failures explicitly, and retries transient ``IOError`` and
   ``OSError`` failures.

-  **Windows:** Fix, the selected dependency scanner is now checked by
   ``checkWin32DependencyToolAvailability`` before expensive
   optimization or deleting the previous build, skipping the check when
   cached scan results already cover the build. External build
   directories not representable in the MBCS code page are rejected for
   legacy Dependency Walker, and download failure messages point to
   ``--assume-yes-for-downloads``.

-  **Windows:** Fix, ``raiseWindowsError`` called ``GetLastError()``
   separately for the code and formatted message and raised the
   ``WindowsError`` compatibility alias, so exceptions could carry
   inconsistent details or lack the proper Windows error type. The error
   code is now captured once before formatting and raised through
   ``ctypes.WinError``.

-  **Windows:** Fix, WinLibs GCC 15.3.0 expands its default manifest
   path without escaping spaces, breaking MinGW links in paths with
   spaces or overridden GCC prefixes.
   ``_workaroundMingwDefaultManifest`` copies ``default-manifest.o``
   into a relative build directory and passes it through ``-B`` and the
   object path, skips the workaround for clean paths on Python 3.8 and
   later, reports manifest lookup failures, and rejects build or working
   directories on different drives.

-  **macOS:** Fix, code signing a large standalone program could fail
   when the list of files exceeded the command line length limit, e.g.
   for ``torch`` builds. ``codesign`` is now invoked in batches that fit
   the command line while preserving file order.

-  **Linux:** Fix, static libpython linking on musl failed because
   ``_locale`` needs ``-lintl``, and musl ``ldd`` reports
   unresolved-symbol relocation errors for runtime-loaded modules while
   still listing dependencies. ``intl`` is now added when the host
   Python configuration needs it, module linker libraries come from the
   target specification, and ``ldd`` output is accepted for this case
   when dependencies were listed.

-  **Linux:** Fix, static libpython selection on Debian only preferred
   the ``-pic.a`` archive for Python 3, and Debian Python 2 static
   archives could be considered PIC based on ``PY_CORE_CFLAGS`` despite
   being non-PIC. Debian's ``-pic.a`` archive is now preferred for
   Python before 3.14 independent of the Python major version, static
   linking is skipped for Debian Python 3.14 and later, and Debian
   Python 2 static archives are treated as non-PIC.

-  **Container:** Fix, PyPA container compilation without a requested
   Python version used whatever ``python3`` was default in the image. It
   now prefers the matching current CPython in ``/opt/python`` and
   otherwise selects the highest ABI-compatible interpreter available,
   prefixing container commands with the resulting ``PATH`` setup.

-  **Compatibility:** Fix, Unicode equality and inequality helpers read
   ``PyUnicode_GET_LENGTH`` and the string kind before ensuring legacy
   strings were ready on Python below 3.12, violating the PEP 393 API
   contract. Both operands are now readied first, with assertions
   replacing the previous readiness checks.

-  **Compatibility:** Fix, ``from`` imports were not fully compatible
   with CPython: a missing attribute could import an unrelated sibling
   module, circular imports were not resolved through ``sys.modules``,
   and ``ImportError`` lacked ``name``, ``path``, and ``name_from``
   attributes on Python 3.7 and later. Missing sibling imports are no
   longer attempted, ``sys.modules`` is only consulted for the circular
   import case, not-found fromlist imports are no longer dropped, and
   missing ``sys.modules`` entries are treated as not found while
   ``None`` entries remain blocked.

-  **Compatibility:** Fix, ``int()`` with an explicit base on ``bytes``
   and ``bytearray`` values bypassed CPython's fallback when
   ``PyLong_FromString`` rejected whitespace, underscores, or subclass
   inputs. It now calls ``int()`` itself on fallback so error handling
   and accepted syntax match CPython.

-  **Compatibility:** Fix, internal module reloads did not preserve
   ``sys.modules`` entries made by the module itself, and another thread
   could reuse or unpublish loader state it did not own. Saved entries
   now track the owning interpreter and module identity, are restored
   only when ``sys.modules`` still refers to the loaded module, and
   internal and extension reloads preserve replacements made during
   execution.

-  **Compatibility:** Fix, zero-argument ``super()`` in contraction
   scopes checked the ``__class__`` cell before resolving the object
   argument, so deleted first arguments, lambdas, and type-parameter
   scopes raised different errors than CPython. The object argument is
   now resolved first, matching CPython's error order and messages.

-  **Compatibility:** Fix, some ``ImportError`` and
   ``ModuleNotFoundError`` errors lacked CPython's ``name``, ``path``,
   and ``name_from`` attributes, and halted imports with a ``None``
   entry in ``sys.modules`` were not reported as halted. Failed imports
   now build their exceptions through shared ``RAISE_IMPORT_ERROR*``
   helpers, report ``import of ... halted; None in sys.modules``, and
   handle extension suffixes and module paths reference-safely.

-  **Compatibility:** Fix, the Python 2 fallback for
   ``time.process_time`` used wall-clock time on all platforms, so
   timers and profiling measured wall time instead of CPU time.
   Non-Windows Python 2 now uses ``time.clock``, while Windows keeps
   wall-clock time because ``time.clock`` is not process CPU time there.

-  **Compatibility:** Fix, cached allocators were not initialized on
   Python 3.5, and dictionary, list, string, and dialog allocations
   bypassed the Nuitka allocator helpers. ``initNuitkaAllocators`` now
   runs on Python 3.5 too, those allocations use ``NuitkaMem_*`` and
   ``NuitkaObject_*``, and ``Nuitka_Unicode_AsWideCharString`` handles
   PEP 393 data and embedded NULs using ``NuitkaMem_Malloc``.

-  **Compatibility:** Fix, generated Python source for constants used
   built-in names directly, so shadowed builtins such as ``float``,
   ``complex``, ``bytearray``, ``slice``, ``set``, ``frozenset``,
   ``frozendict``, and ``range`` produced wrong values. Constant source
   now references the function's real builtins, and unsupported
   sequence, dictionary, or positional unpack forms fail loudly instead
   of generating invalid source.

-  **Compatibility:** Fix, ``NuitkaMem_Calloc`` called ``PyMem_Calloc``
   unconditionally, but that API only exists from Python 3.5. Older
   Python versions now get a zero-filling fallback using
   ``NuitkaMem_Malloc`` with a multiplication overflow check.

-  **Compatibility:** Fix, scanning package paths for installed
   extension modules mixed package and module candidates, ignored
   extension suffix priority, and did not mark installed extension
   modules as packages. Package ``__init__`` candidates and module
   candidates are now matched separately by suffix priority, installed
   extension modules are registered with the correct package attributes
   and paths, and saved internal module entries include their module
   pointer so fallback matching cannot select an unrelated module.

-  **Compatibility:** Fix, Python 2 ``int()`` and ``long()`` with an
   explicit base did not match CPython for float bases, bases outside
   the C ``int`` range, unicode inputs, or byte strings with embedded
   NULs. Float bases now raise the same ``TypeError``, out-of-range
   bases fall back to calling the type, unicode values use
   ``PyInt_FromUnicode`` or ``PyLong_FromUnicode``, and embedded-NUL
   bytes fall back to the Python-level call.

-  **Compatibility:** Fix, Python 2 ``unicode()`` encoding and errors
   arguments could silently truncate at embedded NULs, and unicode
   concatenation or append did not preserve empty-string identities like
   CPython. Embedded NULs are now rejected, empty operands return the
   other object directly, and empty resize results use the interned
   empty string with correct reference handling.

-  **Compatibility:** Fix, dynamically looked up callable and class
   names could convert non-string names without a type-name fallback or
   disturb exception state, and Python 2 classic instances did not
   expose ``__class__`` and ``__dict__`` directly. Lookups now use
   string helpers with type-name fallbacks, preserve exception state,
   and handle classic instance attributes.

-  **Compatibility:** Fix, star imports did not propagate assignment
   errors, Python 3 import errors truncated non-string or non-ASCII
   import names, parent module lookup required C-string conversion, and
   invalid ``isinstance()`` or ``issubclass()`` arguments missed
   CPython's error messages. These paths now preserve errors, format
   full import names, find parents through Unicode helpers, match
   CPython messages, and apply abstract subclass recursion checks only
   on Python 3.10 and later.

-  **Compatibility:** Fix, generator frame exception fields were cleared
   on return on Python before 3.7, where those fields hold the caller's
   exception until the runtime restores it. Clearing is now limited to
   Python 3.7 and later.

-  **Compatibility:** Fix, asynchronous generator ``asend()``,
   ``athrow()``, and ``aclose()`` awaitables did not match CPython's
   version-specific throw arity, reuse, close, and ``GeneratorExit``
   behavior, and could lose exception context or mis-manage ``asend()``
   arguments. Awaitable state transitions now follow CPython, completion
   and reuse errors preserve context, and Python 3.15 early arity checks
   apply.

-  **Compatibility:** Fix, keyword unpacking with ``**mapping`` did not
   follow CPython's mapping protocol when a dictionary subclass overrode
   iteration, and error handling for ``keys()`` lookup and calls
   differed across Python versions. Dictionary iteration is now used
   only when the iterator slot is not overridden, through
   ``DICT_CHECK_BUILTIN_ITERATION``, mapping key iteration helpers
   implement CPython-compatible errors including Python 3.15
   translation, and dictionary updates reuse the same runtime helpers.

-  **Compatibility:** Fix, unpacking in calls, classes, and dictionary,
   list, set, and tuple displays evaluated all star operands before
   merging them instead of interleaving evaluation and merging like
   CPython 3.9 and later, so side effects and error ordering could
   differ. Star operands are now evaluated and merged incrementally,
   dictionary merge and keyword validation are shared through
   ``complex_call_helper_dict_merge`` and
   ``complex_call_helper_dict_validate``, duplicate-key and non-string
   keyword errors match CPython including Python 3.5 intersection
   semantics, and set add/update and dictionary update operations are
   marked as potentially raising.

-  **Module:** Fix, internal module loading and ``find_spec`` mishandled
   loader state: loader objects were shared so ``load_module`` and
   ``is_package`` could resolve the wrong entry, reloading internal
   modules lacked lock and state checks, and failed imports could remove
   them from ``sys.modules``. Loader objects are now per entry, internal
   module reloads are guarded, failed imports preserve state, relative
   names in ``find_spec`` resolve against the package, and the loader
   exposes its module root leaf.

-  **Module:** Fix, extension and internal module loading state was
   inconsistent during reentrant single-phase initialization, and
   multi-phase extension modules were not published in ``sys.modules``
   before execution. Extension module state now stays consistent on
   reentrant loads, the real module is published before multi-phase
   execution, and internal modules are tracked in a saved
   ``sys.modules`` mapping and restored correctly when unloading.

-  **NoGIL:** Fix, free-threaded Python builds running with the GIL
   enabled at runtime were still treated as no-GIL in several builtin
   and dictionary paths. A new ``isFreeThreadedPython`` distinction and
   ``_NUITKA_GIL_PROTECTED`` flag now choose GIL-protected
   implementations based on the actual runtime GIL setting, also for
   adapted Python header caching.

-  **NoGIL:** Fix, the ``sys._getframemodulename`` replacement returned
   a borrowed module name reference from the frame globals without
   taking a new reference, which is unsafe on free-threaded builds. It
   now uses a lookup returning a new reference.

-  **NoGIL:** Fix, module variable and builtin reference code assumed a
   free-threaded build always ran without the GIL, and module variable
   accessors could use borrowed values unsafely when the runtime GIL was
   enabled. A new ``hasGuaranteedRuntimeGil`` check now controls
   borrowed references and cleanup behavior for free-threaded builds
   with the GIL enabled.

-  **NoGIL:** Fix, free-threaded builds running with the GIL enabled did
   not pass the configured runtime GIL setting to ``PyConfig``, and
   ``PYTHON_GIL`` could interfere during initialization outside
   standalone mode. The configuration is now propagated, with
   ``PYTHON_GIL`` temporarily unset and restored around initialization
   for non-standalone builds.

-  **NoGIL:** Fix, merging dictionaries through ``**`` unpacking and
   ``dict.update()`` could iterate caller dictionaries directly while
   another thread modified them. Exact dictionaries are now copied
   before merging or iterating, ``DICT_COPY`` uses ``PyDict_Copy`` on
   free-threaded builds, and complex-call helpers copy star dictionaries
   unless a runtime GIL is guaranteed.

-  **NoGIL:** Fix, compiled cell reads, writes, deletes, and frame local
   or closure inspection accessed cell contents without synchronization,
   and closure inspection could assert on empty cells. Cell operations
   now use lock-aware helpers and hold temporary references when the
   runtime GIL is not guaranteed, closures are read directly from
   function objects, and empty cells report ``ValueError``.

-  **NoGIL:** Fix, compiled function, generator, coroutine, and async
   generator hashes used non-atomic counters that could duplicate values
   or produce the reserved ``-1`` hash under free-threaded execution.
   Counters are now atomic per type and masked to avoid ``-1``, and
   bound methods compare by function identity instead of counter values.

-  **NoGIL:** Fix, compiled generators used non-atomic state transitions
   and unsynchronized yield-from, frame, and name access, risking races
   on free-threaded Python. State transitions now use atomic claims,
   yield-from and frame or name access are synchronized, delegated
   iterators remain visible during throw and close on Python before
   3.13, and reentrant throw errors match CPython.

-  **NoGIL:** Fix, exception traceback reads, attachments, and
   ``__traceback__`` assignments were not synchronized with concurrent
   threads, and generated code manipulated tracebacks directly.
   Traceback operations now use critical sections and owned references,
   frame traceback attachment and exception line restoration use
   centralized runtime helpers, and concurrent traceback replacement is
   covered.

-  **NoGIL:** Fix, generator, coroutine, and async generator awaitable
   state, awaiting flags, and reentry handling were not consistently
   atomic or shared, risking races during closure cleanup, throw lookup,
   and frame inspection. Shared helpers now use atomic updates for
   state, names, frames, closures, and throws, and awaitable reentry,
   close, delegate cleanup, and finalization match CPython.

-  **NoGIL:** Fix, debug builds asserted on a zero reference count
   during garbage collection traversal of compiled frames, functions,
   generators, coroutines, and async generators, because the
   free-threaded garbage collector can traverse objects after queued
   references were merged. A new ``CHECK_OBJECT_GC_TRAVERSE`` check
   permits a zero count under ``Py_GIL_DISABLED`` and is used in their
   ``tp_traverse`` implementations, and frame traversal asserts the
   exact frame type directly.

-  **NoGIL:** Fix, the recursive annotation code object cache used
   non-atomic loads and stores under ``Py_GIL_DISABLED``, so concurrent
   threads could race on the cached code object. Cache reads now use
   atomic acquire loads and initialization uses compare-exchange,
   releasing the losing unmarshalled code object and reusing the
   published one.

-  **NoGIL:** Fix, debug refcount assertions could fail during
   concurrent biased reference count merges under ``Py_GIL_DISABLED``
   because reading the local and shared fields separately could tear. A
   new ``Nuitka_CheckObjectRefcnt`` helper handles immortal counts and
   merge transitions safely and is now used by ``CHECK_OBJECT``,
   ``CHECK_OBJECT_X``, deep object checks, and direct call or builtin
   attribute checks.

-  **Onefile:** Fix, POSIX temporary directory creation only checked
   whether a path existed, so an attacker-controlled directory or
   symlink could be reused. Existing temporary directories must now be
   real directories owned by the current user with ``0700`` permissions,
   and recursive directory creation failures propagate to the normal
   temp-file error instead of continuing.

-  **Onefile:** Fix, the Windows onefile bootstrap parent process could
   load system DLLs such as ``profapi.dll`` from the wrong directory
   when shell or splash-screen APIs delay-loaded them. Its DLL search
   order is now restricted to system DLLs before those APIs are used.

-  **Onefile:** Compressor startup and failure diagnostics were
   improved: a missing compressor file is detected before invocation
   with a hint that Nuitka may have changed during compilation, and
   ``OSError`` or non-zero exits now report actionable error messages
   instead of tracebacks.

-  **Onefile:** Fix, the payload main filename was only learned while
   unpacking, so cached payloads and DLL mode children could miss it,
   and DLL mode children did not close payload data before running the
   DLL. The main filename is now resolved from the first
   table-of-contents entry after reading the payload header, DLL mode
   children close payload data before running the DLL even with a cached
   payload, and payload path expansion failures abort immediately.

-  **Onefile:** Fix, the ``{PROGRAM}`` template expanded to the
   extracted executable's ``argv[0]`` in DLL mode instead of the
   original executable path. It now uses ``getBinaryPath()`` when the
   payload runs in DLL mode, and the documentation states that extracted
   executables receive the original program path as ``argv[0]``.

-  **PGO:** Fix, PGO with MSVC and ClangCL requires LTO, but automatic
   LTO could be disabled for large module counts and ``--pgo-c`` with
   ``--lto=no`` was not rejected. LTO now stays enabled for MSVC PGO,
   and combining ``--pgo-c`` with disabled LTO or an unsuitable 32-bit
   ClangCL host gives an actionable error.

-  **PGO:** Fix, serializing global values for Python PGO leaked the
   module and qualname references and left an error state when a string
   ID lookup failed. The references are now released and the error state
   cleared immediately on either failure.

-  **Profiling:** Fix, Linux hardware perf counters used incorrect
   ``exclude_kernel`` and ``exclude_hv`` bit positions and did not apply
   group ioctls when resetting, starting, or stopping instruction and
   cycle counters. Counter descriptors are now marked close-on-exec and
   closed idempotently on setup or read failures, reads retry on
   ``EINTR``, CPU counters are omitted from diffable reports, and
   ``cProfile`` profiling disables the profiler in a ``finally`` block.

-  **Scons:** Fix, file prefix mapping used ``--file-prefix-map=``,
   which Clang rejects and ``ccache`` does not recognize for
   cross-directory cache hits, and was skipped for a ``.`` source
   directory or mismatched path forms. It now uses
   ``-ffile-prefix-map=``, maps absolute and normalized paths as needed,
   handles MSVC ``/pathmap:``, requires Apple Clang 12, and normalizes
   clcache prefix-map arguments.

-  **Scons:** ClangCL builds now pass ``-fwrapv`` through ``/clang:``,
   matching the signed integer overflow wrapping semantics of GCC,
   Clang, and Zig.

-  **Scons:** Fix, Zig builds used the ``ccache`` setup and could place
   cached object files incorrectly. Zig now uses dedicated local and
   global cache directories via ``NUITKA_CACHE_DIR_ZIG`` instead, with
   its cache paths excluded from dependency cache keys.

-  **Scons:** Fix, GCC LTO linking passed ``-flto=N`` even when ``make``
   was unavailable, so older GCC ``lto-wrapper`` aborted instead of
   linking. Parallel LTO flags are now used only for more than one job
   when ``MAKE`` or ``make`` is available, with the warning emitted only
   in that case, so linking falls back to plain ``-flto``.

-  **Scons:** Fix, module builds using static libpython did not pass
   module linker libraries, and backend and offset Python link
   configuration was duplicated. Link configuration is now shared in
   ``SconsPythonBuild``, and module linker libraries are passed for
   static libpython links.

-  **Scons:** Fix, static system archive selection via
   ``linkSystemLibrary`` was also used for shared object and module
   builds, although archives may not be position-independent. Static
   archives are now preferred only for executables.

-  **Scons:** Fix, the adapted Python header cache directory contains
   the Nuitka version and leaked into compiler include paths, so paths
   changed between Nuitka versions. It is now registered as a stable
   include root, keeping compiler paths stable without changing which
   cached headers are read.

-  **Scons:** Fix, ``c23_embed`` resource mode failed with Clang,
   ClangCL, and Zig when a constant blob started with BOM bytes that
   Clang rejects in ``#embed`` resources. A harmless byte is now
   prepended to a copy and skipped with ``clang::offset(1)``, while the
   checksum is still computed from the original blob.

-  **UI:** Fix, ``--project`` builds failing to import ``uv_build`` only
   reported that it was not installed. The error now includes the
   underlying import error and explains that ``[build-system].requires``
   must be installed in the environment running Nuitka, because Nuitka
   does not install build requirements automatically.

-  **UI:** Fix, ``--project-name`` warned that it has no effect without
   ``--project`` even when main entry points were provided. The warning
   is now only emitted when no main entry points are given.

-  **UI:** Fix, Nuitka crashed when started with missing or unusable
   stdout or stderr streams, e.g. from a service or parent process
   without standard output, even when C compilation had succeeded. A new
   ``isTerminalStream`` helper checks for ``isatty`` before querying
   streams, progress bars disable for non-terminals, missing streams are
   skipped when flushing and redirecting output, ``decodeData`` handles
   missing ``sys.__stdout__``, and the SCons subprocess routes missing
   stdout or stderr to the null output device.

-  **Watch:** Fix, Nuitka-Watch could select a Python installation
   without ``pipenv``, especially under Anaconda, and failed later. It
   now always requires ``pipenv`` for watched Python installations and
   reports an actionable error telling how to install it or adjust
   ``PATH`` when none is found.

-  **Zig:** Fix, Zig builds defaulted to the native CPU model, making
   binaries require host CPU features. They now default to ``baseline``
   and pass the target architecture to the link step; GCC and Clang
   style ``-march`` names are normalized for Zig, and the Zig package on
   macOS was updated to 0.17.1.

-  **Zig:** Fix, the ``ziglang`` package was only pinned to ``0.17.1``
   on macOS and unpinned elsewhere. It is now pinned to ``0.17.1`` on
   all platforms.

-  **FreeBSD:** Fix, overflow exception masking used legacy
   ``fpgetmask()``/``fpsetmask()`` and could lose other floating-point
   exception masks. It now uses ``fedisableexcept(FE_OVERFLOW)``,
   preserving the other masks.

-  **FreeBSD:** Fix, path decoding aborted when creating a ``UTF-8``
   locale failed on macOS, FreeBSD, and NetBSD. It now falls back to
   ``C.UTF-8`` and ``en_US.UTF-8`` before aborting.

Package Support
===============

-  **Standalone:** Added the missing implicit imports of ``asyncio``,
   ``gi._signature``, and ``gi.docstring`` for ``gi._gi``, so these
   modules are included in standalone builds. (Added in 4.4.1 already.)

-  **Standalone:** Added support for compiling ``js2py``, with
   workarounds for versions before 0.75. ``Eval`` in
   ``js2py.host.jseval`` gets explicit scope arguments so js2py's
   wrapper detection leaves it alone, ``js2py.translators.translator``
   now implicitly imports ``js2py.pyjs``, and ``fix_js_args`` in
   ``js2py.utils.injector`` wraps compiled functions with an exact
   positional signature because their fake code objects cannot be
   re-created and the argument count is derived from ``co_argcount``.
   (Added in 4.4.1 already.)

-  **Standalone:** Added support for newer ``PyAV`` versions, including
   the missing implicit ``av._cyutil`` dependency. (Added in 4.4.2
   already.)

-  **Standalone:** Added the missing implicit import for the
   ``pyvisa_py`` backend to ``pyvisa``. (Added in 4.4.2 already.)

-  **Standalone:** Added the missing implicit imports of
   ``pyexcel_io.readers``, ``pyexcel_io.writers``, and
   ``pyexcel_io.database`` for ``pyexcel_io``. (Added in 4.4.2 already.)

-  **Standalone:** Added missing implicit imports for
   ``deepspeed.ops.op_builder.*``, which ``deepspeed`` discovers at
   runtime with ``pkgutil.iter_modules``.

-  **Standalone:** Added ``keyrings.alt.*`` to the implicit imports of
   ``keyring`` and added a package entry for ``keyrings.alt`` with its
   metadata and backends.

-  **Standalone:** Added ``lib/lib_lightgbm*`` DLLs alongside
   ``bin/lib_lightgbm*`` for the ``lightgbm`` package, so both library
   layouts are included.

-  **Qt:** Avoided including unused Qt QML data files when a QML
   module's ``prefer`` points into embedded resources and its plugin DLL
   already provides the QML, JavaScript, and asset files, while keeping
   ``qmldir``; designer assets and Qt Creator metadata such as
   ``qmltypes``, ``metainfo``, and Markdown files are also skipped.

-  **Plugins:** Added ``faiss.swigfaiss`` and its ``swigfaiss_avx2``,
   ``swigfaiss_avx512``, and ``swigfaiss_sve`` variants to the modules
   compiled as bytecode, since the SWIG-generated wrappers gain nothing
   from compilation.

-  **Standalone:** Added collection of ``libiomp5md.dll`` and
   ``libomp.dll`` for conda-forge ``numpy`` installations on Windows
   when the ``conda-meta`` metadata shows MKL BLAS
   (``libblas-*_mkl.json``) and ``llvm-openmp`` metadata files.

-  **Standalone:** Added implicit imports for the
   ``jaxlib.mlir.dialects`` dependencies of
   ``jax._src.lib.mlir.dialects``.

-  **Standalone:** Added support for ``tensorflow_probability``, with
   implicit imports for ``tensorflow_probability.python`` subpackages
   when ``tensorflow`` is available and ``jax.scipy.linalg`` and
   ``jax.scipy.special`` for its JAX backend modules.

-  **Standalone:** Added the missing implicit imports of
   ``_xxsubinterpreters`` and ``_interpreters`` for
   ``dependency_injector`` 4.47.0 through 4.48.1 modules, whose limited
   ABI wheels query the current interpreter ID through these private
   modules.

-  **Standalone:** Added the ``zoneinfo._zoneinfo`` implicit dependency
   for ``pandas._libs.tslibs.timezones`` on ``pandas`` 3.1 and later.

-  **Standalone:** Added support for ``OpenGL`` package resources,
   including ``raw/_declarations/*.dat`` data files, implicit imports
   for the ``OpenGL`` and ``OpenGL.raw`` modules, and platform-specific
   ``OpenGL.Tk`` backends, so OpenGL 4 declaration lookups work in
   standalone builds.

-  **Standalone:** Added support for ``toga-core`` 0.6 and later backend
   entry points, resolving installed backend entry point modules into
   generated implicit imports for ``toga.platform``.

-  **Standalone:** Added support for ``WebView2`` runtime files on
   Windows, including the ``Microsoft.Web.WebView2.Core.dll`` and
   ``Microsoft.Web.WebView2.WinForms.dll`` data files and matching
   ``WebView2Loader`` DLLs for ``x86``, ``x86_64``, and ``arm64``.

-  **Standalone:** Added support for ``flet`` lazy exports, querying
   Flet's public ``_LAZY`` export mapping at runtime and adding target
   modules and module-child imports so lazy-exported attributes are
   included, plus raw ``web`` data files for ``flet_web``.

-  **Standalone:** Fix, the ``tzdata`` package data entry used ``dirs``
   for ``zones``, so the time zone data files were not included. It now
   uses ``patterns`` for ``zones``.

-  **Standalone:** Added the ``tzdata.zoneinfo`` implicit dependency for
   ``zoneinfo._common`` when the module is available, supporting the
   zoneinfo fallback.

-  **Standalone:** Extended Tkinter plugin Tcl/Tk library searches to
   include ``/usr/local/lib/tcl...`` and ``/usr/local/lib/tk...`` paths
   and ``/usr/local/lib`` as a library directory on non-Windows systems,
   as used in manylinux containers.

-  **Standalone:** Added support for ``itk`` configuration modules,
   including the empty ``Configuration`` package directory and implicit
   imports for ``itk.Configuration.*`` in standalone builds.

-  **Standalone:** Added support for ``paddlepaddle-gpu`` NVIDIA DLLs on
   Windows ``x86_64``, including sibling NVIDIA package directories
   ``cublas``, ``cuda_nvrtc``, ``cuda_runtime``, ``cudnn``, ``cufft``,
   ``curand``, ``cusolver``, ``cusparse``, and ``nvjitlink``.

-  **Plugins:** Added the ``angle`` GLFW plugin package on Windows
   alongside the native ``nt`` plugins.

-  **Plugins:** Fix, ``TorchHubPlugin`` string constant extraction used
   the legacy ``ast.Str`` node, which is no longer compatible on Python
   3.14. It now uses ``ast.Constant`` on Python 3.8 and later and
   ``ast.Str`` only on older versions.

New Features
============

-  **Windows:** Added support for POSIX Windows Python flavors,
   including Cygwin and MSYS2 POSIX. Nuitka now detects them and parses
   the Windows version, uses a ``PosixWindows`` target with POSIX path
   and ``/dev/shm`` and ``/tmp`` mount handling, and adjusts
   SCons/cyglink handling for standalone builds with PE/COFF extension
   modules. Unsupported ``--run`` and onefile usage are rejected.

-  **DLL Mode:** Reworked ``--mode=dll`` shared library builds to
   produce a standalone distribution folder and host binding files
   selected by ``--dll-header-language``, with C as default, Rust, or
   none. The library exports ``run_code(argc, argv, dll_filename,
   fork_only)`` for native hosts without CPython headers, supports host
   threads and multiprocessing via ``fork_only``, and exposes
   ``__compiled__.dll`` and ``__compiled__.dll_filename``.

-  **Plugins:** Package configuration ``when`` expressions now expose
   the platform identifiers ``posix``, ``bsd``, ``freebsd``,
   ``openbsd``, ``netbsd``, ``aix``, and ``sunos``.

-  **Plugins:** Added the ``decideBytecodeLineNumbers`` and
   ``decideBytecodeColumnNumbers`` plugin hooks to keep or normalize
   line numbers and omit PEP 657 column spans when demoting modules to
   bytecode. Standard library modules now have line numbers normalized
   and column spans omitted outside full compatibility mode.

-  **Windows:** Added ``--cf-protection`` support for MSVC and ClangCL,
   mapping ``branch`` and ``full`` to Control Flow Guard and ``return``
   and ``full`` to CET Shadow Stack. Zig builds for Windows x86
   architectures also enable the requested protection, and the UPX
   plugin rejects the combination.

-  **Plugins:** Added the ``onFrozenModuleAst`` hook, which lets plugins
   inspect or modify the parsed AST of modules demoted to bytecode after
   the built-in normalizations, with the module name, source filename,
   and package flag available.

-  **Container:** Added support for PyPA ``manylinux`` and ``musllinux``
   containers, mapping container Python versions to their
   ``/opt/python/cpX.Y...`` interpreter layout including free-threaded
   ``t`` ABIs, with container family specific version validation.

-  **Python 3.16:** Added support for the ``??`` None-coalescing
   operator. Operands are evaluated from left to right and the first
   value that is not ``None`` is returned by identity without truth
   testing or repeated evaluation, implemented by reformulating the
   ``Coalesce`` boolean operation through a temporary outline value.

   .. code:: python

      print(0 ?? fail())
      # 0, fail() is not called

-  **PGO:** Added Clang C-level PGO support for ``--pgo-c``, including
   profile generation with ``-fprofile-instr-generate``, merging through
   the compiler's matching ``llvm-profdata`` tool, cleanup, and compiler
   settings; ``clcache`` now invalidates cached objects when Clang PGO
   profile contents change. C-level PGO handling moved into a dedicated
   ``PgoC`` module, ClangCL no longer assumes MSVC-compatible options,
   and Clang can use ``--pgo-c`` without LTO.

-  **Release:** Added SHA256 checksum verification for pinned tool
   downloads using ``tool-download-hashes.json``, with the new
   ``--allow-download-checksum-mismatch`` option to accept changed
   downloads explicitly. Downloads now use atomic cache replacement and
   detect incomplete transfers, unverified HTTPS-to-HTTP fallback
   prompts before using HTTP while pinned downloads keep automatic
   fallback, and a checksum maintenance tool and documentation were
   added, with the hash registry packaged with Nuitka.

-  **Plugins:** Added standalone-mode warnings when ``QtMultimedia`` is
   used without multimedia Qt plugins, suggesting
   ``--include-qt-plugins=multimedia`` for media playback or capture, or
   when multimedia plugins are included without using the module,
   suggesting omitting the family.

-  **Watch:** Added caching for shared ``pipenv`` virtual environments,
   keyed by lock file contents and interpreter identity, so cases with
   the same lock and Python reuse a complete virtual environment. Pipenv
   runs isolate environment variables, failed syncs retry once in a
   fresh virtualenv, lock files are resolved in temporary environments,
   and compilation runs with the cached environment; ``--reset-pipenv``
   recreates each shared environment once per Watch run.

-  **UI:** Improved terminal message wrapping and error formatting.
   Prose paragraphs now reflow using the actual stream or file
   descriptor width while preserving paragraph breaks and unbroken URLs
   and options, ``sysexit`` gained a ``wrap_text`` parameter enabled for
   long download and rejection messages, interactive ``queryUser``
   prompts are wrapped, and Windows console width is computed for the
   selected descriptor, with zero-column terminals handled safely.

-  **Container:** Added the ``--list-containers`` option to list
   built-in container names and containers offered by active plugins and
   exit, using the new ``getAvailableContainerNames`` helper. Plugin
   container hooks are now exposed through ``Hooks`` and the plugin base
   API.

Optimization
============

-  **Optimization:** Added specialized Unicode implementations for
   ``>=``, ``>``, ``<=``, and ``<`` comparisons, comparing PEP 393 code
   points directly in C instead of calling ``PyUnicode_RichCompare``,
   with generic ``RICH_COMPARE`` dispatch helpers for specialized result
   types.

-  **Optimization:** String conversion for frame debug output, error
   messages, and Python PGO serialization now uses
   ``BUILTIN_STR_OR_UNICODE1`` instead of ``PyObject_Str``, and
   ``BUILTIN_UNICODE1`` releases its result when ``PyUnicode_READY``
   fails.

-  **Optimization:** Permanent dictionaries for constants and the deep
   copy dispatch now use untracked empty dictionaries via
   ``MAKE_DICT_EMPTY_UNTRACKED``, and module variable accessor caching
   uses the GIL protection flag.

-  **Optimization:** Resolved and unresolved binary filename and
   directory paths are now cached for wide-character and host-encoded
   variants, reusing the other variant when resolution does not change
   the path and avoiding repeated short-path resolution.

-  **PySide6:** Improved standalone handling by disabling Qt logging
   unless Qt plugin debugging is enabled, avoiding Shiboken's
   ``files.dir`` probing and repeated ``inspect.getsource`` calls for
   compiled modules, and running the plugin test in isolated mode.

-  **Optimization:** Added ``Nuitka_PyUnicode_FromObject``,
   ``Nuitka_Unicode_FindChar``, and ``Nuitka_Unicode_Substring``, which
   ready legacy strings and copy directly from PEP 393 representations;
   import name resolution, directory name stripping, and Python 2
   Windows extension module normalization now use them.

-  **Optimization:** Added hard import detection for ``os.fspath`` on
   Python 3.6 and later, eliminating calls with exact ``str`` or
   ``bytes`` arguments at compile time, with an ``OS_FSPATH`` helper
   matching ``PyOS_FSPath`` errors including Python 3.13 ``__fspath__ =
   None`` handling.

-  **Optimization:** Locals dictionary escaping now marks only local
   variables of the scope whose dictionary escaped, instead of every
   active local variable of enclosing scopes, and name usage collection
   iterates the same scoped variables instead of scanning all active
   variables.

-  **Optimization:** Restored lowering of built-in module imports to
   direct module references by detecting built-in modules by module kind
   again, while preserving import argument side effects and routing
   import code generation through the helper API.

-  **Optimization:** Module lookup now checks the internal module flag
   before comparing loader entry names, skipping comparisons for entries
   that cannot match.

-  **Optimization:** Added ``importlib.util`` as a hard import and
   specialized ``importlib.util.find_spec`` calls for compiled modules
   through ``Nuitka_FindSpec``, using loader entries for module specs,
   supporting relative names and internal modules, and falling back to
   ``importlib.util.find_spec`` otherwise.

-  **Scons:** Added Windows loader hardening flags for dependent load
   paths, NX compatibility, dynamic base, high-entropy VA, and
   terminal-server awareness, and enabled clang-cl ThinLTO, dead-code
   elimination, reproducible timestamps, and version-aware
   import-library handling for MSVC and MinGW.

-  **Optimization:** Temporary build targets now use a sanitized ASCII
   result stem when safe, so PE export-directory DLL names and PDB
   references match the final binary name instead of embedding
   ``_nuitka_temp``, falling back for reserved or non-ASCII names.

-  **Scons:** ELF builds now use function and data sections, RELRO,
   immediate binding, and section garbage collection, with
   ``-fno-ident``, ``-fno-semantic-interposition``, and ``-fno-plt``
   where supported; MSVC and ClangCL compile reproducibly with
   ``/Brepro``, debug builds enable ``_FORTIFY_SOURCE``, macOS dead
   stripping is enabled, full CF protection enables Control Flow Guard
   exception handling, and ELF build IDs are dropped.

-  **Python 3.7+:** Added ``ctypes._aix`` as a hard import with matching
   helper guards for Python 3.7 and later.

-  **Packages:** Removed the anti-bloat rules that avoided the optional
   built-in accelerators of ``bisect``, ``datetime``, and ``heapq``,
   since the performance loss was not worth the size savings.

-  **Scons:** Linux Clang builds now detect a usable ``ld.lld`` or
   ``LLVMgold.so`` linker before automatic LTO, using ThinLTO with
   ``--ld-path`` and ``-flto-jobs`` and disabling LTO for old Clang or
   missing compatible linkers.

-  **Optimization:** The Linux and macOS Python build scripts now
   compile release Python with ``-fno-asynchronous-unwind-tables`` and
   ``-fno-unwind-tables``, while debug builds keep frame pointers and
   unwind tables for reliable C backtraces.

-  **Optimization:** Stripped GCC, Clang, and Zig builds now compile
   without unwind tables and discard residual ``.eh_frame`` and
   ``.comment`` sections through a linker script for GNU ld.bfd and LLD,
   skipping it when custom linker overrides or linker scripts are used.
   Mach-O ``__eh_frame`` and ``__unwind_info`` sections are removed with
   ``llvm-objcopy`` during post-processing, including the onefile
   bootstrap, with a warning when it is unavailable.

-  **Imports:** Added opt-in lazy imports via the new ``lazy-imports``
   package configuration section, schema, and YAML validation. Matching
   unconditional top-level imports in compiled modules are deferred
   until first use, with support for aliases, from-imports, relative
   imports, builtin shadowing, and excluded imports.

-  **Optimization:** Large constant results of string padding,
   expansion, replacement, join, translate, and ``str.format``
   operations are no longer folded at compile time. Their sizes are
   modeled with large-constant value shapes instead, and a host
   ``MemoryError`` during constant folding no longer turns into a static
   ``MemoryError`` in compiled code.

-  **Optimization:** Fixed-size and bounded C allocations now assert
   success instead of generating ``MemoryError`` branches, removing
   checks from hot paths including dictionary presizing, exception
   groups, PGO buffers, list and string helpers, and managed dict inline
   values initialization.

-  **Optimization:** Keyword argument handling now skips redundant key
   type and duplicate checks for exact unicode dictionaries, and
   duplicate keyword errors are reported properly in optimized builds
   instead of asserting.

-  **Optimization:** The guaranteed runtime GIL setting is now cached in
   global compiler state during option parsing and reused for module
   references, generated builtin references, and complex call helpers
   instead of querying options repeatedly.

-  **Optimization:** Unused closure variable removal now runs for
   outline bodies and receives the relevant trace collection, class
   namespace propagation reconsiders unused variables when propagation
   was inhibited, and variable unregistration verifies identity so
   another variable with the same name is not removed.

-  **Optimization:** Reworked compiled function call handling to use
   shared argument binding and positional default helpers, simplify
   generated positional call paths, and replace ``__defaults__``
   atomically under free-threading. Compiled object name access is now
   shared between functions, methods, generators, and type aliases, and
   call, argument, unbound method, and exception-construction errors
   preserve their exception context. Calls without the GIL are faster
   and handle value references and concurrent ``__defaults__``
   replacement correctly.

-  **Optimization:** Branch conditions for ``if``, ``while``, and
   conditional expressions are now built directly, avoiding a second
   truth test through ``__bool__`` for negated conditions on Python 3.7
   and later, and preserving CPython's branch truth-test line
   attribution on Python 3.8 through 3.11.

-  **Optimization:** Compressed trailing alphabetic string sequences in
   the constants blob, encoding runs such as ``"a"``, ``"b"``, ... with
   a dedicated tag and suffix count, with the data composer and runtime
   decoding the implied suffix strings.

-  **Optimization:** Stopped emitting a duplicate constant blob accessor
   for the ``code`` resource mode, reusing the accessor already declared
   in ``blobs.h`` and removing the redundant
   ``_NUITKA_CONSTANTS_FROM_C23_EMBED`` branches from the constants blob
   helpers.

-  **Optimization:** Duplicate parameter checking in
   ``ParameterSpec.checkParametersValid`` rescanned all parameter names
   for every parameter. It now tracks seen names in a set, avoiding
   quadratic behavior while preserving the Python 3.15 error message
   variant.

-  **Optimization:** Improved dictionary copying for sparse and subclass
   dictionaries. ``DICT_COPY`` now uses a safe sparse fallback that
   preserves source mutation checks and key equality failures,
   ``DICT_SUBCLASS_COPY`` and ``ExpressionDictSubclassCopy`` support
   dictionaries using built-in iteration, and copy operations account
   for exceptions and side effects. Function cloning and ``TO_DICT``
   handle copy failures and side effects, and sparse-copy coverage was
   added to the unpacking tests.

-  **Optimization:** Frame caching is now decided during code generation
   instead of static guard-mode classification during tree building.
   Frames are cached only when they can be reached again in a loop or a
   repeated function call, avoiding unnecessary cached frames and adding
   caching in loops where it makes sense.

-  **Optimization:** Package configuration files are now read by a
   generated parser for the YAML subset they use instead of PyYAML, with
   module entries parsed lazily when accessed, making typical
   compilation about 37% faster than PyYAML with the C extension. Inline
   PyYAML copies were removed, and general YAML files now use PyYAML
   from the private pip space.

-  **Optimization:** Precomputed the ``builtin_exception_specs`` mapping
   from ``builtin_exception_names`` and reused it in
   ``ExpressionBuiltinExceptionRef`` instead of building specs per call,
   and added positional argument specs for ``UnicodeTranslateError``,
   ``UnicodeDecodeError``, and ``UnicodeEncodeError``.

-  **Optimization:** Added ``ExpressionTypeCheckMapping`` and
   ``ExpressionTypeCheckMappingP2`` nodes with the
   ``hasShapeSlotMappingSubscript`` shape query, folding mapping
   protocol checks to constants for known builtin types and falling back
   to ``PyMapping_Check``; keyword unpacking error handling now uses
   them, Python 2 checks preserve old-style ``__getitem__`` lookup side
   effects, and match type-check nodes are now marked Python 3.10+.

-  **Optimization:** Added ``hasShapeFlagMatchSequence`` and
   ``hasShapeFlagMatchMapping`` shape queries and folded
   ``ExpressionMatchTypeCheckSequence`` and
   ``ExpressionMatchTypeCheckMapping`` to constants when the value shape
   determines the match type, with coverage added to
   ``MatchingTest310.py``.

-  **Optimization:** Class ``__prepare__`` namespace validation now uses
   ``makeExpressionTypeCheckMapping`` instead of checking for a
   ``__getitem__`` attribute, allowing shape-based folding and
   ``PyMapping_Check`` semantics.

-  **Optimization:** Exception state analysis now tracks published and
   preserved exception state through trace collections, removing unused
   ``StatementPublishException``, frame exception preservation, and
   restore statements when a safe runtime GIL is guaranteed. Unused
   exception publication is replaced with traceback attachment
   preserving line numbers and Python before 3.12 behavior, implicit and
   explicit ``raise`` statements are split so only explicit re-raises
   count as exception-state access, and unpublished exception state is
   released only at return or loop exits leaving its scope.

-  **Optimization:** Implemented ``importlib.metadata.entry_points``
   lookup in the new ``Nuitka_ImportlibMetadata_EntryPoints`` runtime
   helper, which walks ``sys.meta_path`` distribution finders, includes
   compiled distribution metadata, deduplicates normalized distribution
   names, and delegates filtering and return type to each Python
   version's ``EntryPoints`` or ``SelectableGroups``. Calls are
   generated directly with optional keyword parameter dictionaries, line
   number updates, and dictionary cleanup.

Anti-Bloat
==========

-  **Packages:** Avoided the unused ``sysconfig`` import in ``ctypes``
   on Python 3.13 and 3.14, except on Android and POSIX Windows where it
   is needed to locate the dynamically linked libpython, so platforms
   with direct libpython access no longer include ``sysconfig`` through
   ``ctypes``. (Fixed in 4.4.1 already.)

-  **Packages:** Avoided the lazy ``sysconfig`` import in ``ctypes`` on
   Python 3.15 and later, except on Android and POSIX Windows, avoiding
   ``sysconfig`` distribution scans in standalone builds. (Fixed in
   4.4.1 already.)

-  **Packages:** Fixed the ``psutil`` platform constant replacements
   turning boolean flags such as ``psutil.LINUX`` and ``psutil.MACOS``
   into integers, and avoided auto-following the implementations of
   other platforms, e.g. ``psutil._pswindows`` on Linux, so standalone
   builds only include the matching backend. (Fixed in 4.4.1 already.)

-  **Anti-Bloat:** Fixed ``no-auto-follow`` rule precedence so user
   configuration overrides standard configuration, then the most
   specific target namespace wins, then the most specific using module
   namespace, with ``allow`` overriding only lower precedence rules;
   earlier matching entries no longer always win.

-  **Dask:** Fixed the ``dask-ml`` distribution name lookups and
   ``dask_ml._compat`` replacement, restricted the ``fsspec`` and
   ``joblib`` Dask replacements to builds with ``use_dask`` and an
   available ``distributed`` module while avoiding Python 3-only ``raise
   ... from None`` syntax, and moved pyarrow implicit imports from
   ``dask.dataframe`` to the ``pyarrow`` modules that need them.

-  **Packages:** Avoided auto-following the optional remote filesystem
   backends of ``pyarrow.fs`` (``pyarrow._azurefs``, ``pyarrow._gcsfs``,
   ``pyarrow._hdfs``, and ``pyarrow._s3fs``), with messages explaining
   how to include them explicitly.

-  **Packages:** Fixed the ``scipy`` ``suppress_warnings`` replacements
   to use ``contextlib.contextmanager`` instead of the nonexistent
   ``contextmanager`` module, updating configuration checksums.

-  **Packages:** Updated the docscrape anti-bloat rules for ``pyarrow``,
   ``scipy``, ``seaborn``, and ``sklearn``, removing the obsolete MSVC
   workaround replacement, allowing ``pydoc`` usage for ``scipy`` and
   ``seaborn``, and adding the ``sklearn.externals._numpydoc.docscrape``
   rule.

-  **Packages:** Extended the ``xgboost`` cleanup workaround to also
   disable ``_LIB.XGDMatrixFree`` calls like the existing booster
   cleanup handling.

-  **Anti-Bloat:** Validated ``lazy-imports`` package configuration
   values as lists of absolute module names and rejected invalid
   plugin-provided lazy import targets with actionable errors instead of
   accepting malformed entries.

-  **Anti-Bloat:** Fix, an error in anti-bloat ``context`` code aborted
   compilation for the package. The failure is now warned about and only
   the affected package config is disabled while compilation and sibling
   configs continue, and a new ``decideBytecodeCache`` plugin hook
   vetoes bytecode caching for modules whose source transforms may be
   incomplete.

-  **Packages:** Added replacements for the TensorFlow, JAX, and NumPy
   distribution backends of ``tensorflow_probability`` so copying a
   compiled distribution method calls ``clone()`` instead of
   ``types.FunctionType()``.

-  **Packages:** Changed the ``pandas`` testing removal replacement to
   delete ``from pandas import testing`` lines instead of assigning
   ``testing = None``.

-  **Packages:** Avoided auto-following optional dependencies in package
   configurations where fallbacks exist: ``typing_extensions`` for
   ``imgui_bundle``, ``numba``, ``numpy``, ``pathspec``, ``pygame``,
   ``scipy``, and ``xarray``; ``packaging`` for ``PIL``; ``tomli`` for
   ``pydantic.mypy`` without ``mypy``; ``pkg_resources`` for
   ``pygame.pkgdata`` and ``pytz`` in standalone builds without
   ``setuptools``; and ``importlib_metadata`` for
   ``sqlalchemy.util.compat`` on Python 3.8 and later.
   ``fsspec.compression`` and ``urllib3`` now avoid importing
   ``backports.zstd`` when unavailable.

-  **Packages:** Restricted the ``toga.platform``
   ``get_platform_factory`` replacement to ``toga-core`` versions before
   0.6, since newer versions use entry points.

-  **Packages:** Replaced direct ``os.listdir`` probing in
   ``itk.support.base`` with ``pkgutil.iter_modules`` enumeration of the
   compiled ``itk.Configuration`` package in standalone builds.

Organizational
==============

-  **Debian:** Added the ``--assume-yes-for-downloads`` option to the
   Debian mentors upload tool and passed it to the release documentation
   check, so downloads needed by that check can be allowed without
   prompting. (Added in 4.4.1 already.)

-  **Debian:** Fix, permission fixing for copied Debian build trees
   missed empty directories and the root directory, and the copy helper
   for writable GnuPG homes did not skip agent sockets or restrict
   permissions to the owner. It now covers the whole tree, skips ``S.*``
   entries in the GnuPG home, keeps ``debian/pbuilder-hookdir`` hooks
   executable, and sets copied files and directories to owner-only
   permissions. (Fixed in 4.4.2 already.)

-  **Debian:** ``pbuilder`` builds did not recover from transient
   package download failures and their output was not retained. They now
   make up to three attempts for such failures, log to ``/var/tmp``, and
   configure apt retries in the chroot with the ``H01apt-retries`` hook.
   (Fixed in 4.4.2 already.)

-  **Debian:** Debian mentors uploads could not create GnuPG agent
   sockets in the mounted home and did not synchronize the clock or
   check ``debuild`` failures. Uploads now use a writable ``GNUPGHOME``
   copy, synchronize the time first, and run ``debuild`` with error
   checking in the right directory. (Fixed in 4.4.2 already.)

-  **Debian:** Fix, the pbuilder hook testing the installed Debian
   package ran tests with ``/usr/bin/nuitka2`` unconditionally and
   failed when that entry point was not installed. The test is now only
   run if the executable exists. (Fixed in 4.4.3 already.)

-  **Release:** Fixed the package data patterns to include both
   ``LICENSE`` and ``LICENCE`` files in inline copies, added the missing
   ``optcomplete``, ``libbacktrace``, and ``hmac_sha256`` files,
   corrected the ``aix_dll_addr`` inline copy path, and included the
   ``generate_header`` templates. (Fixed in 4.4.2 already.)

-  **Quality:** Added the missing Windows ``.cmd`` launchers for
   ``autoformat-nuitka-source-stdio`` and ``nuitka-watch``, locating
   Python through ``PATH`` or the VS Code alias file like the other tool
   launchers. (Added in 4.4.2 already.)

-  **Release:** Fixed the older setuptools fallback launcher generation
   to use ``_getEntryPoints`` and pass package and function names to
   ``runner_script_template`` like the newer setuptools path. (Fixed in
   4.4.4 already.)

-  **UI:** The version output now reports ``GIL: yes (free-threaded
   build)`` when a free-threaded Python runs with the GIL enabled
   instead of plain ``yes``.

-  **Quality:** The ``clangd`` checker now ignores ``tests/dll`` host
   sources, which include headers generated at test time by
   ``--mode=dll``.

-  **Quality:** Added ``UP025`` to the ignored ``ruff`` checks.

-  **Docs:** Documented the Nuitka Unicode, ``os.fspath``, immortal
   reference, string conversion, and specialized rich comparison helpers
   in the Developer Manual as replacements for the corresponding CPython
   APIs, including caveats for ``PyUnicode_GET_LENGTH`` readiness and
   the new search and substring helpers.

-  **Project:** Added compiler invariants and coding standards to the
   agent rules, covering OOM and ``MemoryError`` modeling, exception
   alignment, borrowed values, C runtime contracts, node design, return
   conventions, optional values, filesystem helpers, templates, and
   staging hygiene.

-  **Quality:** Fixed the stdio auto-formatter integration to normalize
   paths, redirect formatter output to stderr, and flush formatted
   output, while guarding a missing Biome binary, escaping package names
   in relative import cleanup, reusing updated code for the second
   substitution, and correcting ``.dist`` path detection and Zed ignore
   and file type configuration.

-  **Quality:** Improved editor configuration: Zed now recognizes
   ``Containerfile``, ``*.scons``, and syntax test sources, formats JSON
   and JSONC, disables Ruff import organization, and configures clangd
   header insertion; inline copies are skipped during indexing, YAML
   package configuration matching and limits were expanded in VS Code
   and Zed, and Zed tasks and a cross-platform tool wrapper were added.

-  **Quality:** Fixed copyright attribution paths for moved and removed
   files, corrected the doubled slash for ``OptionsNannyPlugin.py``,
   added ``nuitka-vmprotect-keygen`` to the plain files list, and
   applied the resulting headers to the affected files.

-  **Quality:** Removed the unused ``--not-installed-is-no-error``
   option and version check from the ``pyright`` checker, since no
   caller used it.

-  **Release:** Fixed Scons inline copy selection for packaging so
   ``scons-4.3.0`` is only included for Windows Python versions before
   3.7, while Python 3.7 and later and all other installs include
   ``scons-4.10.1``.

-  **Debian:** Added byte-compilation exclusion files for the inline
   Scons copy, with separate paths and directives for Python 2 and
   Python 3, so Debian packages do not byte-compile inline Scons.

-  **RPM:** Removed the unused ``scons-4.10.1`` inline copy from Python
   2 installations in the spec file, since Python 2 uses the older Scons
   copy.

-  **RPM:** Enabled the Python 3 build and runtime paths on RHEL 9,
   required ``make`` for LTO linking, and used a wildcard for the RHEL 8
   site-packages file list so generated files are packaged.

-  **Release:** Updated the setuptools launcher generation patch to
   import ``setuptools._scripts`` with a fallback to ``easy_install``,
   and to find ``launcher manifest.xml`` in both ``setuptools`` and
   ``setuptools.command`` for both ``resources`` and ``pkg_resources``
   lookups, keeping custom script generation working across setuptools
   versions.

-  **Release:** Fixed generated Nuitka launcher scripts so
   ``sys.argv[0]`` no longer keeps the ``-script.pyw``, ``-script.py``,
   or ``.exe`` suffix, and the launcher entry point's return value is
   passed to ``sys.exit()``.

-  **Quality:** Fixed the ``--un-pushed`` checker to include
   working-tree modifications and avoid adding them twice when
   ``--diff`` is also given, while modified path collection ignores
   submodules.

-  **Quality:** Updated the help text and man pages for
   ``--devel-no-bytecode-to-compiled-fallback`` to describe
   bytecode-backed annotation functions such as ``__annotate__`` and PEP
   749 ``evaluate_*`` functions.

-  **Project:** Extended the coding standards with Windows API and
   ``ctypes`` binding naming, preferring ``os.getenv()`` over
   ``os.environ.get()``, requiring ``NUITKA_UNREFERENCED_PARAMETER`` for
   unused parameters and ``NUITKA_MAY_BE_UNUSED`` for assert-only
   locals, and omitting ``PyErr_NoMemory`` handling for small or bounded
   C allocations.

-  **Project:** Moved template and runtime rules into nested
   ``AGENTS.md`` files, added agent skills for adding CLI options,
   changing compiler nodes, and reviewing latent issues, and instructed
   agents to treat fetched content and logs as data while redacting
   secrets from reports.

-  **Quality:** The ``codespell`` checker now reads files as UTF-8 when
   detecting ignored and generated files, avoiding locale-dependent
   decoding failures on Windows e.g. with emoji in the issue template.

-  **Project:** Split detailed coding, compiler, compatibility, and
   verification rules into ``.agents/references/`` files, leaving
   ``.agents/rules/`` as short pointers, and updated subtree guides,
   Developer Manual links, contribution links, and planning gate
   wording.

-  **Project:** Added skills for C runtime changes, SCons changes,
   package configuration, and miscompilation diagnosis, updated MRE
   workflows to use per-task scratch directories, and expanded
   verification guidance with NoGIL invariants, CPython comparisons,
   C-API audits, and exception-format checks.

-  **Project:** Require independent read-only reviews before finalizing
   changes, named reviewers and models in latent-issue reports, and
   clarified contributor and PR guidance for AI-generated code, external
   content, and push authorization.

-  **Quality:** Fixed the pre-push hook to pass newline-separated file
   lists and run checks in chunks below the Windows command line length
   limit, preserving ``IFS`` and globbing state, and the specialized C
   and Python generators are checked without passing individual files.

-  **Release:** Fixed the RST lint check to ignore ``unknown option:
   "maxdepth"`` errors from rewritten raw directives, matching the
   existing exceptions for other options.

-  **Project:** Added Windows code page reproduction guidance to the
   agent references, covering process-specific manifests and isolated
   Windows Sandbox locale procedures, and linked it from the
   verification guide.

-  **Docs:** Documented cached onefile payload validation in the
   Developer Manual, including the CRC32 and timestamp-based metadata
   checks, their performance purpose, and the non-security trust
   assumptions.

Tests
=====

-  Added C host examples and tests for ``--mode=dll`` covering basic
   loading, bundled data files, host threads, and ``multiprocessing``,
   registered the DLL test suite with a ``--skip-dll-tests`` option, and
   extended the standalone attribute checks for ``__compiled__.dll`` and
   ``__compiled__.dll_filename``.

-  Fixed test requirement lookup for directories to consider
   ``__main__.py``, the main program, or ``__init__.py``, detected
   ``--mode=package`` and ``--mode=module`` in both test arguments and
   project options, and initialized the PDB filename in module mode; the
   CPython comparison now merges ``NUITKA_EXTRA_OPTIONS`` and adapts
   distutils test ``pyproject.toml`` files.

-  Made the PyPI-pytest, DLL, and installer test runners executable to
   match the other test runner scripts.

-  Skipped ``BuiltinSuperTest_3`` on Python 3.12.0 through 3.12.2, where
   CPython raises ``SystemError`` while compiling class-scope inlined
   comprehensions referencing ``__class__`` (gh-114828).

-  Added tests for ``__class__`` and ``__dict__`` access on Python 2
   classic instances and for unbound method receiver validation.

-  Restricted ``testSharedDefaults`` in ``ClosureThreadedTest313.py`` to
   Python 3.14.7 and later or GIL builds, because free-threaded CPython
   before 3.14.7 races when replacing ``__defaults__`` (gh-154821).

-  Added a container compilation test suite covering
   ``--list-containers``, standalone and onefile compilation, report
   completion, and image reuse, and added the
   ``wasCompilationSuccessful`` compilation report helper for use in
   Nuitka-Watch.

Cleanups
========

-  **Windows:** The buffer size passed to ``swprintf`` during onefile
   temporary path expansion counted bytes instead of wide characters. It
   now counts wide characters as the API expects, with no behavior
   change since timestamp strings fit the buffer either way. (Fixed in
   4.4.2 already.)

-  Removed the dead generic module value lookup and the unused module
   dictionary value access code.

-  Consolidated the standard library removal helpers into
   ``_removeIfPresent`` and limited the multiprocessing removal to
   Win32.

-  Regenerated the specialized node mixins and expression bases for the
   updated hard import call node naming and removed stale aliases for
   replaced importlib metadata nodes.

-  **Windows:** Noted that the ``FormatMessage`` error message buffer is
   intentionally left for process exit, since it is only used right
   before exiting.

-  Stopped generating redundant aliases for inherited child mixins and
   hard import call bases, reducing generated node code.

-  Removed the always-zero import level from ``ExpressionImportName``
   nodes, simplifying them and removing dead C code.

-  **Scons:** Moved the Python include path, adapted header directory,
   link libraries, and full names indication onto the SCons environment.

-  Restructured node mixin generation to classify node classes by base
   classes rather than kind strings, generate child mixins for abstract
   node classes too, and have concrete classes use node-specific mixin
   aliases.

-  Removed duplicate standard library exclusions for ``ensurepip``,
   ``select``, and ``Tkinter`` and dead Tkinter-first import detection
   ordering.

-  Moved standard library rules for ``ctypes``, ``curses``, ``idlelib``,
   and ``multiprocessing.util`` to the standard library configurations,
   and the ``wsgiref.simple_server`` and ``urllib.request`` rules to the
   Python 3 standard library configuration.

-  Used bounded ``vsnprintf`` with explicit termination for
   ``PRINT_FORMAT``, replaced ``PyOS_snprintf`` with ``snprintf``, and
   asserted ``const_str_empty`` initialization in
   ``Nuitka_Unicode_New``.

-  Added ``getBoolTypeName()`` to select ``nuitka_bool`` when truth
   checks can raise and ``bool`` otherwise, and used it for ``bool()``,
   ``not``, and condition temporaries while simplifying conditional
   truth prediction.

-  Removed the unused ``cStringIO`` hard import entry and the unused
   ``makeTypingModuleTrust`` helper with its imports.

-  Reworked helper-based C-API call code generation around ``CArg``,
   ``ConstantArg``, ``TupleArg``, and ``OptionalArg`` descriptors,
   centralizing argument evaluation, borrowed value promotion, and error
   exits; expression nodes now provide ``mayRaiseExceptionOperation``,
   version-specific ``compile`` and type parameter nodes were split, and
   several manual code paths were corrected.

-  Removed the unused ``ExpressionLocalsMappingVariableRefOrFallback``
   node.

-  Replaced ``(void)`` casts for unused parameters with
   ``NUITKA_UNREFERENCED_PARAMETER`` and marked assert-only locals
   ``NUITKA_MAY_BE_UNUSED`` in C helpers and templates.

-  **Windows:** The Win32 input dialog now allocates and frees its
   result buffer through ``NuitkaMem_Calloc`` and ``NuitkaMem_Free`` and
   uses the Nuitka wide-string and exception helpers.

-  Consolidated container unpacking helpers and call construction across
   dictionary, list, and set unpacking, and shared sequence literal,
   sync and async function, and sync and async with statement
   reformulation paths.

-  Split comma-separated and shell-pattern repeatable options in their
   parsing actions and recognized them as list options, so option
   getters use normalized lists directly and deferred splitting was
   removed from data file, plugin, flag, and warning mnemonic getters.

-  Simplified the module variable accessor caching decision to a single
   condition.

-  Removed unreachable version branches and duplicate non-free-threaded
   dictionary lookup fallbacks, which simplified Python 3.14 dictionary
   allocation when freelists are disabled, and removed dead pre-3.10
   preprocessor branches from the uncompiled generator send fallback.

-  Documented that coroutine GC traversal deliberately skips
   ``__name__`` and ``__qualname__`` because plain strings cannot
   participate in reference cycles.

-  Moved the pre-3.13 no-op free-threaded atomic and critical-section
   macros from ``allocator.h`` to ``cpython_api_compat.h`` so all
   headers can use them.

-  Moved the ``nuitka/prelude.h`` include before the macOS ``unistd.h``
   include in ``MainProgram.c`` for better MonolithPy integration.

-  Replaced the ``atomicwrites`` inline copy with a native
   ``withAtomicWrite`` helper in ``FileOperations`` that performs atomic
   replacement with directory ``fsync`` on POSIX and ``MoveFileExW`` on
   Windows, and removed the Debian dependency on
   ``python-atomicwrites``.

-  Centralized generated node child parameter naming with an ``_arg``
   suffix for ``object`` and ``sentinel``, regenerated
   ``ExpressionBuiltinIter2`` to use ``sentinel_arg``, updated the
   iterator extractor, and silenced ``redefined-builtin`` warnings in
   ``PythonSourceCodeGeneration`` for the built-in ``sentinel`` name.

-  Kept the uninitialized ``_kw_list_get_data`` declaration in the
   resource reader only for ``__IDE_ONLY__`` and moved
   ``Nuitka_ResourceReaderFiles_nb_truediv`` after the
   ``Nuitka_ResourceReaderFiles_Type`` definition to avoid duplicate
   static declaration warnings and a forward declaration.

-  Replaced manual ``os.path.dirname`` and ``os.path.join`` sibling-path
   construction with the ``getFilenameNextTo`` helper.

Summary
=======

This release is currently under active development and is not yet
feature-complete.

.. include:: ../dynamic.inc
