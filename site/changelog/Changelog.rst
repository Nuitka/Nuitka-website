:orphan:

#################
 Current Release
#################

.. include:: ../changelog/changes-hub.inc

In this document, we track the per-version changes and comments for
|NUITKA_VERSION_MINOR| down to Nuitka 2.0 release.

.. contents:: Table of Contents
   :local:

********************
 Nuitka Release 4.5
********************

This release focuses on Python 3.15 and initial Python 3.16
compatibility, further work on free-threaded Python, improved
optimization, standalone DLL builds, Clang C-level profile-guided
optimization, and package support.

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

-  Fix, dictionary displays with several explicit key-value pairs on
   Python 3.5 and later could insert pairs before the remaining keys and
   values had been evaluated, differing from CPython in the order of
   hashing and exceptions. The keys and values in each group of explicit
   pairs are now evaluated before insertion, with references protected
   and released correctly on errors.

   For example, both keys must be evaluated before the first key is
   hashed.

   .. code:: python

      class Key:
          def __init__(self, value):
              self.value = value
              print("evaluate", value)

          def __hash__(self):
              print("hash", self.value)
              return self.value

      result = {Key(1): "a", Key(2): "b"}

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

-  Fix, optimizing a ``type()`` call with an invalid argument count into
   a raised ``TypeError`` dropped the evaluation side effects of its
   arguments. The arguments are now evaluated before the error is
   raised.

   For example, the argument evaluation must still print before the
   invalid call raises ``TypeError``.

   .. code:: python

      type(print("evaluated"), 42)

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

-  Fix, improved compatibility of optimized ``sys.modules`` lookups when
   using dynamically computed module names. Ordinary dictionary behavior
   is preserved for other keys.

-  Fix, duplicate keyword errors are reported properly in optimized
   builds instead of asserting.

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

-  **Windows:** Fix, WinLibs GCC 15.3.0 can fail to link executables
   when its default manifest path contains spaces or its GCC prefix is
   overridden. Nuitka now uses a build-local copy of the manifest object
   when needed and reports manifest lookup failures explicitly,
   including when the build and working directories are on different
   drives.

-  **Windows:** Fix, temporary build targets now use a sanitized ASCII
   result stem when safe, so PE export-directory DLL names and PDB
   references match the final binary name instead of embedding
   ``_nuitka_temp``, falling back for reserved or non-ASCII names.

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

-  **Compatibility:** Fix, reloading compiled or extension modules could
   undo replacements made by the modules themselves in ``sys.modules``.
   The loader now preserves those replacements and associates saved
   module state with the correct interpreter and module.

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
   and paths, and fallback matching respects module identity.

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

-  **Module:** Fix, shared loader objects could cause ``load_module``
   and ``is_package`` to resolve the wrong module. Loader state is now
   tracked per module, reload and failed import handling preserve the
   correct state, and relative names in ``find_spec`` are resolved
   against the package.

-  **Module:** Fix, reentrant single-phase extension module
   initialization could leave the loader state inconsistent, and
   multi-phase extension modules were not registered in ``sys.modules``
   before execution. The loader now preserves consistent module state
   during loading and unloading.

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

-  **Scons:** Fix, Clang-based compilers (including ClangCL and Zig)
   could reject constant blobs beginning with BOM bytes in ``c23_embed``
   resource mode. A workaround preserves the original embedded data and
   its checksum.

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

-  **macOS/BSD:** Fix, path decoding aborted when creating a ``UTF-8``
   locale failed on macOS, FreeBSD, and NetBSD. It now also tries
   ``C.UTF-8`` and ``en_US.UTF-8`` before reporting a failure.

Package Support
===============

-  Fixed the ``psutil`` platform constant replacements turning boolean
   flags such as ``psutil.LINUX`` and ``psutil.MACOS`` into integers.
   (Fixed in 4.4.1 already.)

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

-  **Standalone:** Avoided including unused Qt QML data files when a QML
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

-  **Standalone:** Added support for backend discovery via entry points
   in ``toga-core`` 0.6 and later. The previous platform factory
   replacement remains limited to older versions.

-  **Standalone:** Added support for Microsoft WebView2 runtime files on
   Windows, including the Core and WinForms managed assemblies as data
   files and the native ``WebView2Loader`` DLL for the target
   architecture (``x86``, ``x86_64``, or ``arm64``).

-  **Standalone:** Added support for lazy exports in ``flet``, so the
   modules needed for dynamically imported attributes are included. Also
   included the ``web`` data directory of ``flet_web``.

-  **Standalone:** Fixed the inclusion of the ``zones`` data file from
   ``tzdata`` and added the missing dependency on ``tzdata.zoneinfo``
   when available. This supports the ``zoneinfo`` fallback on systems
   without the corresponding system time zone database.

-  **Standalone:** Extended Tkinter plugin Tcl/Tk library searches to
   include ``/usr/local/lib/tcl...`` and ``/usr/local/lib/tk...`` paths
   and ``/usr/local/lib`` as a library directory on non-Windows systems,
   as used in manylinux containers.

-  **Standalone:** Fixed discovery and inclusion of ``itk``
   configuration modules. Compiled configuration modules can now be
   enumerated through their importer instead of relying on the presence
   of their Python source files.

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

-  **Standalone:** Improved ``PySide6`` handling by disabling Qt logging
   unless Qt plugin debugging is enabled, avoiding Shiboken's
   ``files.dir`` probing and repeated ``inspect.getsource`` calls for
   compiled modules, and running the plugin test in isolated mode.

-  Added replacements for the TensorFlow, JAX, and NumPy distribution
   backends of ``tensorflow_probability`` so copying a compiled
   distribution method calls ``clone()`` instead of
   ``types.FunctionType()``.

-  Extended the ``xgboost`` cleanup workaround to also disable
   ``_LIB.XGDMatrixFree`` calls like the existing booster cleanup
   handling.

-  Fixed the ``scipy`` ``suppress_warnings`` replacements to use
   ``contextlib.contextmanager`` instead of the nonexistent
   ``contextmanager`` module, updating configuration checksums.

-  Fixed the ``dask-ml`` distribution name lookups and
   ``dask_ml._compat`` replacement.

-  **Standalone:** Moved implicit imports from ``dask.dataframe`` to the
   ``pyarrow`` modules that need them.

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

   For example, generate both C and Rust host bindings for a script:

   .. code:: bash

      python -m nuitka --mode=dll --dll-header-language=C,rust app.py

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

-  **Python 3.16:** Added experimental support for the ``??``
   None-coalescing operator in the Python 3.16 prerelease series.
   Operands are evaluated from left to right and the first value that is
   not ``None`` is returned by identity, without truth testing or
   repeated evaluation.

   .. code:: text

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

-  **Plugins:** Added opt-in lazy imports via the new ``lazy-imports``
   package configuration section, schema, and YAML validation. Matching
   unconditional top-level imports in compiled modules are deferred
   until first use, with support for aliases, from-imports, relative
   imports, builtin shadowing, and excluded imports. The configuration
   requires absolute module names and rejects invalid plugin-provided
   targets with actionable errors. For example, a user package
   configuration for an application that only uses ``json`` in selected
   code paths can contain:

   .. code:: yaml

      - module-name: 'myapp'
        anti-bloat:
          - description: 'defer optional JSON import'
            lazy-imports:
              - 'json'

   With a matching top-level ``import json``, the import is deferred
   until the binding is first used.

-  **Windows:** Added loader hardening flags for dependent load paths,
   NX compatibility, dynamic base, high-entropy VA, and terminal-server
   awareness.

-  **Scons:** Enabled RELRO and immediate binding for ELF builds,
   ``_FORTIFY_SOURCE`` in debug builds, and Control Flow Guard exception
   handling with full CF protection.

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

   For example, the call with a constant string can be folded at compile
   time.

   .. code:: python

      import os

      path = os.fspath("data.txt")

-  **Optimization:** Locals dictionary escaping now marks only local
   variables of the scope whose dictionary escaped, instead of every
   active local variable of enclosing scopes, and name usage collection
   iterates the same scoped variables instead of scanning all active
   variables.

-  **Optimization:** Restored lowering of built-in module imports to
   direct module references by detecting built-in modules by module kind
   again, while preserving import argument side effects and routing
   import code generation through the helper API.

-  **Optimization:** Module lookup skips loader entries that cannot
   match before comparing module names.

-  **Optimization:** Added ``importlib.util`` as a hard import and
   specialized ``importlib.util.find_spec`` calls for compiled modules
   using the loader to obtain module specs and supporting relative
   names, with a fallback to ``importlib.util.find_spec`` when needed.

-  **Python 3.7+:** Added ``ctypes._aix`` as a hard import with matching
   helper guards for Python 3.7 and later.

-  **Scons:** Linux Clang builds now detect a usable ``ld.lld`` or
   ``LLVMgold.so`` linker before automatic LTO, using ThinLTO with
   ``--ld-path`` and ``-flto-jobs`` and disabling LTO for old Clang or
   missing compatible linkers.

-  **Optimization:** Stripped GCC, Clang, and Zig builds now compile
   without unwind tables and discard residual ``.eh_frame`` and
   ``.comment`` sections through a linker script for GNU ld.bfd and LLD,
   skipping it when custom linker overrides or linker scripts are used.
   Mach-O ``__eh_frame`` and ``__unwind_info`` sections are removed with
   ``llvm-objcopy`` during post-processing, including the onefile
   bootstrap, with a warning when it is unavailable.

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
   type and duplicate checks for exact unicode dictionaries.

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

   For example, the user-defined truth test must run only once in the
   following condition on the affected Python versions.

   .. code:: python

      class Probe:
          def __bool__(self):
              print("truth test")
              return False

      if not (Probe() and True):
          print("branch taken")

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
   module entries parsed lazily when accessed. Configuration loading was
   about 37% faster than with PyYAML's C extension in a typical
   compilation. The bundled copy of PyYAML was removed; tools that
   handle general YAML files use PyYAML from an isolated tool
   environment.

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

-  **Optimization:** Specialized ``importlib.metadata.entry_points()``
   lookup respects distribution finders, includes compiled package
   metadata, deduplicates normalized distribution names, and preserves
   the filtering and return types of the Python version in use.

-  **Scons:** Enabled clang-cl ThinLTO, dead-code elimination,
   reproducible timestamps, and version-aware import-library handling
   for MSVC and MinGW.

-  **Scons:** ELF builds now use function and data sections and section
   garbage collection, with ``-fno-ident``,
   ``-fno-semantic-interposition``, and ``-fno-plt`` where supported.
   MSVC and ClangCL compile reproducibly with ``/Brepro``, macOS dead
   stripping is enabled, and ELF build IDs are dropped.

Anti-Bloat
==========

-  Avoided the unused ``sysconfig`` import in ``ctypes`` on Python 3.13
   and 3.14, except on Android and POSIX Windows where it is needed to
   locate the dynamically linked libpython, so platforms with direct
   libpython access no longer include ``sysconfig`` through ``ctypes``.
   (Fixed in 4.4.1 already.)

-  Avoided the lazy ``sysconfig`` import in ``ctypes`` on Python 3.15
   and later, except on Android and POSIX Windows, avoiding
   ``sysconfig`` distribution scans in standalone builds. (Fixed in
   4.4.1 already.)

-  Avoided auto-following ``psutil`` implementations of other platforms,
   e.g. ``psutil._pswindows`` on Linux, so standalone builds only
   include the matching backend. (Fixed in 4.4.1 already.)

-  **Anti-Bloat:** Fixed ``no-auto-follow`` rule precedence so user
   configuration overrides standard configuration, then the most
   specific target namespace wins, then the most specific using module
   namespace, with ``allow`` overriding only lower precedence rules;
   earlier matching entries no longer always win.

-  Avoided auto-following the optional remote filesystem backends of
   ``pyarrow.fs`` (``pyarrow._azurefs``, ``pyarrow._gcsfs``,
   ``pyarrow._hdfs``, and ``pyarrow._s3fs``), with messages explaining
   how to include them explicitly.

-  Updated the docscrape anti-bloat rules for ``pyarrow``, ``scipy``,
   ``seaborn``, and ``sklearn``, removing the obsolete MSVC workaround
   replacement, allowing ``pydoc`` usage for ``scipy`` and ``seaborn``,
   and adding the ``sklearn.externals._numpydoc.docscrape`` rule.

-  **Anti-Bloat:** Fix, an error in anti-bloat ``context`` code aborted
   compilation for the package. The failure is now warned about and only
   the affected package config is disabled while compilation and sibling
   configs continue, and a new ``decideBytecodeCache`` plugin hook
   vetoes bytecode caching for modules whose source transforms may be
   incomplete.

-  Changed the ``pandas`` testing removal replacement to delete ``from
   pandas import testing`` lines instead of assigning ``testing =
   None``.

-  Avoided auto-following optional dependencies in package
   configurations where fallbacks exist: ``typing_extensions`` for
   ``imgui_bundle``, ``numba``, ``numpy``, ``pathspec``, ``pygame``,
   ``scipy``, and ``xarray``; ``packaging`` for ``PIL``; ``tomli`` for
   ``pydantic.mypy`` without ``mypy``; ``pkg_resources`` for
   ``pygame.pkgdata`` and ``pytz`` in standalone builds without
   ``setuptools``; and ``importlib_metadata`` for
   ``sqlalchemy.util.compat`` on Python 3.8 and later.
   ``fsspec.compression`` and ``urllib3`` now avoid importing
   ``backports.zstd`` when unavailable.

-  Restricted the ``fsspec`` and ``joblib`` Dask replacements to builds
   with ``use_dask`` and an available ``distributed`` module, while
   avoiding Python 3-only ``raise ... from None`` syntax.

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

-  Removed the anti-bloat rules that avoided the optional built-in
   accelerators of ``bisect``, ``datetime``, and ``heapq``, since the
   performance loss was not worth the size savings.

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
   files, corrected path names, and applied the resulting headers to the
   affected files.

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

-  **Project:** The Linux and macOS Python build scripts now compile
   release Python with ``-fno-asynchronous-unwind-tables`` and
   ``-fno-unwind-tables``, while debug builds keep frame pointers and
   unwind tables for reliable C backtraces.

-  **Watch:** Fix, Nuitka-Watch could select a Python installation
   without ``pipenv``, especially under Anaconda, and failed later. It
   now always requires ``pipenv`` for watched Python installations and
   reports an actionable error telling how to install it or adjust
   ``PATH`` when none is found.

-  **Watch:** Added caching for shared ``pipenv`` virtual environments,
   keyed by lock file contents and interpreter identity, so cases with
   the same lock and Python reuse a complete virtual environment. Pipenv
   runs isolate environment variables, failed syncs retry once in a
   fresh virtualenv, lock files are resolved in temporary environments,
   and compilation runs with the cached environment; ``--reset-pipenv``
   recreates each shared environment once per Watch run.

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

This release continues the work on newer Python versions and
free-threaded CPython while improving compatibility with CPython across
all supported Python versions. Reworked standalone DLL mode and Clang
C-level PGO are major additions. Faster package configuration loading,
function calls, and many smaller compiler optimizations improve both
compilation and generated code. Package support and dependency handling
also received numerous corrections.

********************
 Nuitka Release 4.4
********************

This release adds very many new features and corrections with a focus on
Python 3.15 official support, experimental cross-compilation targets for
WASI and experimental free-threaded Python builds.

Bug Fixes
=========

-  Fix, when the main module raised an exception during its execution,
   it was unregistered and released like any other module, although its
   code objects and functions can still be used afterwards, e.g. by
   ``__del__`` methods making frames during interpreter finalization,
   which could crash. The main module is now kept registered and
   referenced. (Fixed in 4.3.1 already.)

-  **Python3:** Fix, the ``__path__`` of compiled namespace packages was
   created with the compile time full name of the package, which does
   not necessarily match the ``__name__`` the module has at run time, so
   the namespace path could not find its submodules, e.g. for a nested
   implicit namespace package inside a compiled package. The module
   ``__name__`` attribute is now used. (Fixed in 4.3.1 already.)

-  **Python 3.14+:** Fix, deferred annotations did not account for
   conditional execution, so annotations in blocks that did not run,
   e.g. under ``if TYPE_CHECKING:``, were still included in
   ``__annotations__``, unlike CPython, which only includes such
   annotations if their assignment registered its index in
   ``__conditional_annotations__``. The registration is now done at run
   time and checked when the annotations are created. (Fixed in 4.3.1
   already.)

   .. code:: python

      from typing import TYPE_CHECKING

      condition = True

      if TYPE_CHECKING:
          checked_only: set

      if condition:
          executed: str
      else:
          not_executed: bytes

      # 4.3: all annotations present in "__annotations__"
      # 4.3.1: only annotations of executed statements present

-  **Standalone:** The Tk version 9 interpreter on Windows is now
   created with the ``PATH`` environment variable temporarily removed,
   since Tk loads ICU DLLs dynamically and prefers versioned DLLs found
   in the ``PATH`` over the ones included with Windows, which could make
   the program depend on third party software. (Fixed in 4.3.1 already.)

-  **Plugins:** Fix, the probe that decides whether compiled methods
   need cached wrappers to avoid the unlimited API ``PySide6`` via
   ``SystemError`` in signal slots used temporary bound methods, which
   were not protected from the other bug we normally work around. (Fixed
   in 4.3.1 already.)

-  **Anaconda:** Fix, the ``include/python`` directory used on Windows
   by Anaconda and conda-forge Python since version 3.15 was not
   considered when locating the Python headers, so compilation aborted
   with a message about an unsupported embeddable distribution. (Fixed
   in 4.3.1 already.)

-  **Module:** Fix, the file system paths of loader entries used the
   package prefix that is added to the runtime name when a compiled unit
   is loaded as a package, e.g. producing ``ns/pkg`` instead of ``pkg``,
   so data and resource files were looked up at the wrong location. The
   prefix is now removed for the file system paths. (Fixed in 4.3.1
   already.)

-  Fix, ``dict.fromkeys`` nodes were marked as unable to raise for
   iterables without a known small length, so e.g. unhashable keys or a
   raising iterator could go unhandled and crash. They are now always
   considered able to raise, while the compile time computation remains
   limited to small known iterables. (Fixed in 4.3.2 already.)

-  Fix, isolated mode (``--python-flag=isolated``) still registered the
   meta path based loader's ``sys.path_hooks`` entry, which always
   raised ``ImportError``, so a path hook was present where none should
   be. No path hook is now registered at all. (Fixed in 4.3.2 already.)

-  Fix, the inline ordered dictionary used on Python 2.6 had
   ``setdefault`` return ``None`` instead of the value, which could
   break YAML configuration handling there. It now returns the value
   like the built-in ``dict`` method. (Fixed in 4.3.2 already.)

-  Fix, closing a generator or coroutine before it was started returned
   success without marking it as finished, so its state stayed
   ``GEN_CREATED`` or ``CORO_CREATED`` and a later ``next()`` would
   start the body instead of raising ``StopIteration``. Closing now
   marks it as finished. (Fixed in 4.3.2 already.)

-  Fix, a ``break`` or ``continue`` of a loop created inside a
   ``finally`` block released the pending return value, although it does
   not abandon the ``return``, so a released object could be returned.
   The release now only happens for loops that were active when the
   return handler was entered. (Fixed in 4.3.2 already.)

-  **Python 3.5+:** Fix, coroutine and async generator returns did not
   run the local variable cleanup, so their locals dictionary and the
   values it holds stayed alive after finishing. The return exit now
   releases them like the exception exits already did. (Fixed in 4.3.2
   already.)

-  **Python 3.8+:** Fix, an uncaught ``KeyboardInterrupt`` gave exit
   code 1 instead of the SIGINT style exit code CPython uses since 3.8,
   i.e. ``128 + SIGINT`` on POSIX and ``0xC000013A`` on Windows. (Fixed
   in 4.3.2 already.)

-  **Python 3.13+:** Fix, ``--python-flag=no_warnings`` gave errors,
   since the warning options were applied before the meta path based
   loader was ready, while the interpreter imports the ``warnings``
   module during startup on 3.13. The disabling now happens after the
   loader setup. (Fixed in 4.3.2 already.)

-  **Python 3.14:** Fix, creating single character and empty ``bytes``
   objects used the internal ``_Py_SINGLETON`` macro, which is fragile
   there, and now accesses the runtime static objects directly. (Fixed
   in 4.3.2 already.)

-  **Python 3.14:** Fix, the ``ValueError`` message of ``list.index()``
   did not match CPython 3.14, which uses the static text
   ``list.index(x): x not in list`` instead of naming the value. (Fixed
   in 4.3.2 already.)

-  **Plugins:** Fix, the ``PySide6`` signal workaround kept the receiver
   objects alive, since it held references to the compiled methods
   rather than only to their function objects, which is all that needs
   protection from the over-release issue. Receivers are now released
   normally. (Fixed in 4.3.2 already.)

-  **Plugins:** Fix, the ``PySide6`` signal workaround could crash
   during shutdown, since PySide6 releases the compiled function object
   once too often, potentially after interpreter finalization. A
   keep-alive reference is now leaked for the function to survive this,
   and the wrappers use weak references to the receiver, dropping
   connections and cached wrappers when it is released, which also keeps
   memory usage under control. (Fixed in 4.3.2 already.)

-  **macOS:** Fix, onefile signal forwarding did not handle signals sent
   directly to the bootstrap process, since ``kill(2)`` delivers
   ``si_code == 0`` there rather than ``SI_USER``. Signals are now
   always forwarded on macOS, and the child suppresses the duplicate
   SIGINT it already received from the terminal process group. (Fixed in
   4.3.2 already.)

-  **macOS:** Fix, code signing with a keychain file could fail because
   ``codesign`` only searches the keychains in the user's search list,
   and the temporary copy used for signing was not part of it. The
   temporary keychain is now added to the search list while signing and
   the previous list restored afterwards, and identity names are
   resolved to their unique hashes so other keychains cannot make them
   ambiguous. (Fixed in 4.3.2 already.)

-  **macOS:** Fix, the onefile parent bootstrap could forward SIGINT
   after the child had already received the same signal from the
   terminal process group, so the duplicate arrived only when the
   handler was already running and interrupted the shutdown. When the
   signal did not come from the parent, the handler now waits briefly
   for a possible forwarding while SIGINT is blocked, so a duplicate
   that arrives then is suppressed. (Fixed in 4.3.2 already.)

-  **Compatibility:** Fix, floating point power operations handled
   underflow as an error and infinite results without ``errno`` as
   success. Underflow now gives the zero result, and infinite results
   raise ``OverflowError``, matching CPython's ``_Py_ADJUST_ERANGE1``.
   (Fixed in 4.3.2 already.)

-  **Module:** Fix, loader entry names were always prefixed with the
   package prefix in module mode, even when the compiled unit was built
   under its full dotted name, so imports were attempted with duplicated
   names like ``ns.sub.ns.sub.pkg.models``. Only entries rooted at the
   loaded leaf name are prefixed now. (Fixed in 4.3.2 already.)

-  **Onefile:** Fix, when the child process was terminated by a signal,
   the bootstrap used ``WEXITSTATUS`` on its status, reporting success
   instead of the signal exit code. It now reports ``128 + signal``.
   (Fixed in 4.3.2 already.)

-  **Onefile:** Fix, the compressor failed with ``libzstd`` builds
   without multithreading support, since a positive thread count is
   rejected there. The thread count is now limited to the supported
   range, and the ``zstandard`` fallback uses a single thread. (Fixed in
   4.3.2 already.)

-  **Onefile:** Fix, the child exit code could be lost when the child
   was reaped by the signal handler, since the main wait then got
   ``ECHILD`` and reported 0. The reaped status is now recorded and used
   for the exit code. (Fixed in 4.3.2 already.)

-  **BSD:** Fix, onefile binaries were not linked with ``pthread``,
   although the parent monitoring thread uses ``pthread_create()`` and
   ``pthread_detach()``, which need it on the BSDs as well. (Fixed in
   4.3.2 already.)

-  **BSD:** Fix, defining ``_POSIX_C_SOURCE`` on BSD systems restricted
   the system headers to strict POSIX, hiding BSD specific interfaces,
   e.g. ``getexecpath`` was left undeclared in the onefile bootstrap on
   OpenBSD. It is no longer defined there. (Fixed in 4.3.2 already.)

-  **BSD:** Fix, the ``sendfile()`` fallback for file copying reported
   success even when reading or writing failed, since it returned a
   boolean while the caller compared against -1, and the read error
   check tested the function rather than the byte count. It now returns
   the copied byte count, handles ``EINTR``, completes short writes, and
   is also used on FreeBSD. (Fixed in 4.3.2 already.)

-  Fix, when the stop argument of ``list.index()`` failed its index
   conversion, the ``LIST_INDEX4`` helper released the start index a
   second time, risking a crash from the over-release. It is now only
   released once. (Fixed in 4.3.3 already.)

-  Fix, sequence item access converted oversized indices with
   ``PyNumber_AsSsize_t`` and no exception type, so indices that did not
   fit ``Py_ssize_t`` were clamped to the platform maximum instead of
   raising ``IndexError`` like CPython. The conversion now passes
   ``PyExc_IndexError``, so such indices raise the matching
   ``IndexError``. (Fixed in 4.3.3 already.)

-  Fix, the compiled ``chr()`` used ``PyInt_AsLong`` and replaced
   conversion errors with a generic ``TypeError``, so ``__index__``
   errors did not propagate, floats were accepted on Python 2 and gave
   the wrong message before Python 3.9, and values outside the C ``int``
   range gave the wrong exception. It now uses
   ``Nuitka_PyLong_AsLongAndOverflow``, rejects floats, propagates
   ``__index__`` errors, and gives ``OverflowError`` before Python 3.13
   and ``ValueError`` afterwards. (Fixed in 4.3.3 already.)

-  Fix, ``HAS_ATTR_BOOL2`` did not release the result of the attribute
   lookup after converting it to a boolean, so a reference leaked on
   every call. The result is now released. (Fixed in 4.3.3 already.)

-  Fix, the ``list.copy`` node always registered an exception exit,
   while the code generation assumed that the operation cannot raise, so
   dead code for an error that was never considered was emitted. (Fixed
   in 4.3.3 already.)

-  **Python 2:** Fix, the ``BUILTIN_RANGE3`` helper checked the
   converted end value for failure instead of the converted step value,
   so ``range()`` with an object step that failed conversion left the
   error unhandled and could crash. The step conversion is now checked.
   (Fixed in 4.3.3 already.)

-  **Python 3.12+:** Fix, the replacement for
   ``sys._getframemodulename()`` converted its depth with an unbounded
   ``Py_ssize_t``, so values beyond the C ``int`` range were used for
   frame traversal instead of raising ``OverflowError`` like CPython.
   The conversion now uses ``PyLong_AsLongAndOverflow`` and rejects
   values that do not fit a C ``int``. (Fixed in 4.3.3 already.)

-  **Python 3.15+:** Fix, the meta path based loader set ``__spec__``,
   ``__file__``, and ``__path__`` on extension modules only after
   executing them, so the module code did not see them. The attributes
   are now set before execution, and the module is registered in
   ``sys.modules`` only after it executed successfully. (Fixed in 4.3.3
   already.)

-  **Compatibility:** Fix, in-place addition of a ``list`` or ``tuple``
   with a right value of unknown type used sequence concatenation
   whenever the value was a sequence, so a ``__radd__`` method of e.g. a
   ``tuple`` or ``str`` subclass was ignored. The number add slot of the
   right value is now tried first, and concatenation only happens when
   it is absent. (Fixed in 4.3.3 already.)

   .. code:: python

      class TupleWithRightAdd(tuple):
          def __radd__(self, other):
              return "TupleWithRightAdd.__radd__"


      values = [1]
      values += TupleWithRightAdd((2,))

      # 4.3.2: [1, 2] (wrong)
      # 4.3.3: "TupleWithRightAdd.__radd__" (correct)

-  **Multidist:** Fix, the runners generated for entry points called the
   user main function unconditionally, so importing one in a
   multiprocessing child process executed the program again. The call is
   now guarded by a ``__name__ == "__main__"`` check. (Fixed in 4.3.3
   already.)

-  **Onefile:** Fix, the SIGINT deduplication handler published the last
   SIGINT time only after waiting for a possible parent forward, so
   handlers in other threads could not suppress duplicates during the
   delay, an interrupted sleep shortened the wait, and ``errno`` was not
   preserved for the saved Python handler. It now distinguishes terminal
   delivery where the platform reports it, publishes the timestamp
   before waiting, retries interrupted sleeps, and restores ``errno``.
   (Fixed in 4.3.3 already.)

-  Fix, cloning a ``reversed()`` call node passed its child as
   ``object`` instead of ``object_arg``, which the node constructor does
   not accept, so cloning such a node, e.g. in tuple assignments using
   ``reversed()``, could crash the compiler. The clone arguments now use
   the constructor parameter names. (Fixed in 4.3.4 already.)

-  **macOS:** Fix, app bundles in forced console mode used the regular
   executable name in their ``Info.plist``, so the launcher script was
   not identified correctly. The executable name now gets a ``.sh``
   suffix in that mode. (Fixed in 4.3.5 already.)

-  **Compatibility:** Fix, comparison chains evaluated the right operand
   before the left one, so function calls and other side effects in
   expressions like ``a() < b() < c()`` happened out of order. The left
   operand is now stored in a temporary first, and each comparison uses
   its own temporary, preserving left-to-right evaluation and
   short-circuiting. (Fixed in 4.3.5 already.)

-  **Compatibility:** Fix, ``os.path.isdir`` used ``path`` as its
   argument name, while CPython uses ``s``, so calls with the keyword,
   e.g. ``os.path.isdir(s=...)``, failed. The keyword name is now ``s``,
   and the argument remains positional-only on Windows before Python
   3.8. (Fixed in 4.3.5 already.)

-  Fix, the ``locals()`` expression node did not include its locals
   scope in ``getDetails``, so cloning or displaying the node failed,
   e.g. in unpacking assignments that use ``locals()``. The scope is now
   included.

-  Fix, in-place updates of module variables stored in the module
   dictionary did not keep the previous value alive during the
   operation, so it could be released while still in use, leaving a
   dangling reference. The operation now holds a new reference to the
   value until the update is complete.

-  Fix, the frame scope could be reduced during optimization while node
   replacements were still pending, so the decision was based on an
   untraced state. It now waits for the next pass when any node changed.

-  Fix, the frame locals proxy did not hash the lookup key before
   comparing variable names, so unhashable keys did not raise
   ``TypeError``. The key is now hashed up front, and names with
   different hashes are skipped.

-  Fix, the temporary path template expansion formatted
   ``timeval.tv_sec`` with ``%ld``, which is too narrow where ``time_t``
   is wider than C ``long``, e.g. for the WASI target. It now uses
   ``%lld`` with a cast.

-  Fix, assigning ``__file__`` or other module constants to a local
   variable could crash the optimization in standalone mode, since the
   specialized variable assignment still expected a variable reference
   after constant folding, e.g. where ``__file__`` becomes a path
   relative to the program directory. Such assignments are now converted
   to generic assignments, and the self-assignment checks verify the
   source is a variable reference first.

-  Fix, the set display optimization treated any constant element as
   hashable, so a constant set literal containing an unhashable
   constant, e.g. an empty list, was created at compile time instead of
   raising ``TypeError`` at run time. Constant set creation now requires
   known hashable elements, iteration prediction for single element sets
   only applies to hashable ones, and set creation error exits release
   the created set, so it can be used in boolean conditions.

-  Fix, deferred releases of pinned references were emitted at the end
   of the code scope instead of with the owning reference, and were not
   handled on error exits, so the custom release could happen too late
   or not at all. They are now emitted by the regular release code when
   the owning reference is dropped, and by error exit code for values
   still owned when an error occurs, with the scope end emission removed
   from sub-collectors.

-  Fix, the loader built the containing package name in a fixed size
   buffer without checking the length, so a module name longer than the
   buffer could overflow it. Longer names are now rejected before
   copying, matching the entry name comparison that already rejected
   them.

-  Fix, the safe string helpers did not reserve room for the terminating
   NUL when appending wide strings, and copying wide strings checked the
   buffer while writing instead of checking the source length up front.
   Appending now requires room for two characters, and copying verifies
   the source length first.

-  Fix, cloning function bodies together with an enclosing outline scope
   did not translate their closure and taken variables, so cloned
   generator, lambda, and comprehension bodies could reference variables
   of the original scope. Closure variables and taken variables are now
   translated, with tests for generator and lambda closures in list
   contractions and cloned ``finally`` blocks.

-  Fix, error path checks compared unicode filenames and messages with
   ``strcmp`` on a temporary UTF-8 encoding, which could fail while
   handling another exception. Added
   ``Nuitka_Unicode_CompareWithASCIIString``, which compares ASCII text
   without encoding or raising, and used it for these checks.

-  Fix, a file lock acquired through ``withFileLock`` was released only
   after the ``yield``, so an exception left it held. The release now
   happens in a ``finally`` block.

-  Fix, the retry decorator reported and slept after the final attempt,
   so a final failure was delayed by another retry interval. The retry
   message and sleep now only happen when another attempt remains, and
   the final failure is reported immediately.

-  Fix, ``set`` construction and set displays leaked the partially built
   set when an element expression raised through a nested cleanup block,
   e.g. for ``s = {1, [1, h()]}``. The set now has a local exception
   target and is released before jumping to the enclosing handler.

-  Fix, plugin-provided package extra scan paths were applied to
   subpackages using the parent package directory, so imports could be
   scanned from the wrong location. They now use the candidate directory
   of each subpackage, are only considered when it exists, and missing
   import warnings name the actual import source instead of the
   importing module.

-  Fix, ``StopIteration`` and ``StopAsyncIteration`` subclasses raised
   by generators, coroutines, and async generators were not converted to
   ``RuntimeError``, since the code compared the exception type pointer
   instead of matching the exception. Exception matching is now used, so
   subclasses are converted too.

-  Fix, the handled exception state was not kept in generator,
   coroutine, and async generator objects while they ran, so
   ``sys.exc_info()`` and implicit chaining were wrong, and throwing
   into a suspended object on Python 3.9+ did not chain to its handled
   exception. The handled state is now kept in the object while it runs,
   chained when throwing, and the caller state restored afterwards.
   Saved exceptions are restored and cleared when yielding outside a
   handler on Python up to 3.6, and ``yield from`` preserves the handler
   state across delegation and forwards sent values to delegated
   generators.

   .. code:: python

      def gen():
          try:
              raise KeyError("handled")
          except KeyError:
              yield


      generator = gen()
      next(generator)

      try:
          generator.throw(ValueError("thrown"))
      except ValueError as exception:
          print(exception.__context__)

      # 4.4rc8: None on Python 3.9+ (wrong)
      # 4.4rc9: KeyError('handled')

-  Fix, calls to C functions using ``METH_FASTCALL``, with or without
   ``METH_KEYWORDS``, dispatched with the wrong argument counts and
   tuple usage on some Python versions. The fast call variants are now
   selected by exact flags, and missing error checks and reference
   handling for method descriptors, ``__init__`` results, and called
   objects were added, avoiding leaks on rare errors.

-  Fix, the ``ascii`` specialization used the ``repr`` parameter spec,
   and the ``issubclass`` specialization used the ``isinstance`` spec,
   so argument handling and errors could be wrong. Each now uses its own
   spec.

-  Fix, async methods with class-private names were not mangled, because
   the source or bytecode function builder received the unmangled name,
   so the method was bound under its source name. The mangled binding
   name is now passed for normal and async functions, while the
   function's ``__name__`` stays unmangled like CPython.

-  Fix, the DLL subdirectory search did not normalize the search root
   and parent candidates, so a path with a trailing slash could make the
   walk up to the root loop endlessly. The paths are now normalized and
   termination is asserted.

-  Fix, slice handling had several issues: a step of 1 was optimized
   away although it is observable in the resulting slice, constant
   ``None`` bounds were treated as values, and integer constants were
   not distinguished from other small number constants. Only a ``None``
   step is removed now, ``None`` bounds are unbounded, and integer
   constants use their index value.

-  Fix, the exact frozenset shape mixin overrode the list shape
   predicate instead of the frozenset one, so frozenset exact shapes
   were misreported. It now overrides ``hasShapeFrozensetExact``.

-  Fix, ``close()`` on generators and coroutines returned a boolean
   internally, so compiled frames could not distinguish success from an
   exception or release the close result. The close helpers now return
   the result object, and Python 3.13+ returns the value of a
   ``StopIteration`` raised while handling ``GeneratorExit``.

-  Fix, runtime helpers had several garbage collection and reference
   issues: function objects did not visit their defaults, keyword
   defaults, annotations, type parameters, and annotate functions; type
   parameters were not cloned; function table offset bounds and code
   object description fields were wrong; and coroutine origin frames,
   frozen module detection, and loaded extension module references were
   handled incorrectly. The traversal, cloning, bounds, descriptions,
   frame counting, detection, and references are now correct.

-  Fix, statement code generation replaced the current source reference
   without restoring it, and exception normalization used the statement
   source reference instead of the exception type's. The previous
   reference is now restored in a ``finally`` block, and exception
   normalization uses the exception type's reference.

-  Fix, locals dictionary deletions did not apply tolerated deletions
   correctly, and synchronization did not release the locals mapping.
   Deletions now clear errors when tolerated and raise the proper
   ``NameError`` otherwise, the mapping is released after
   synchronization, and the closure check for ``exec`` uses the correct
   Python version. Exact dictionaries now only raise for a name that was
   never set, while value finalizer exceptions are ignored like CPython.

-  Fix, attaching ``name`` and ``path`` attributes to ``ImportError``
   and ``AttributeError`` overwrote existing references without
   releasing them, and used the outer temporary instead of the actual
   exception object. ``Py_XSETREF`` and the actual exception value name
   are now used.

-  Fix, dual-typed ``int``/``long`` values had multiple bugs, including
   missing truth checks and assignment conversions, incorrect reference
   handling for in-place assignments, and wrong object value accesses.
   Truth checks and conversions were added, references are now released
   and taken correctly, and exception checks use the validity field.

-  Fix, range and xrange element value predictions used off-by-one index
   bounds, mishandled a zero step, estimated lengths incorrectly for
   negative steps, and checked the upper bound in the wrong direction.
   The bounds, length estimates, and direction checks were corrected.

-  Fix, constant dictionary item lookups used the item node's own
   constant instead of the dictionary argument, so the wrong object was
   indexed, and ``dict.get`` extracted side effects from a nonexistent
   ``defaults`` child instead of the default node. Both now use the
   correct operands.

-  Fix, ``importlib.metadata`` integration reported found distributions
   as missing, and the standard and backport entry point value
   references used each other's base classes. Found distributions are
   now successful, and each implementation uses its own base classes.

-  Fix, ignored directory and filename matching was case-insensitive in
   some places but not others, and single suffix strings could be
   treated as iterables of characters. The matching is now shared and
   normalizes both sides.

-  Fix, a class whose name consisted only of underscores produced an
   empty mangling prefix, so private names were mangled differently.
   Such classes now leave private names unmangled, matching CPython.

-  Fix, ``NuitkaCalledProcessError`` did not initialize its base class,
   so the exit code and command were not stored, and missing optional
   tools returned bytes when text was requested and vice versa. The base
   initializer is now called, and the empty result matches the requested
   text or bytes decoding.

-  Fix, module version comparison did not pad detected versions with
   zeros and kept comparing after a detected part was greater, so usable
   Python installations could be rejected. Detected versions are now
   padded, and comparison stops when a part is greater.

-  Fix, cloning class bodies dropped the class name, flags, qualname
   setup, deferred annotations, annotation state, and static attributes,
   and qualname references still pointed at the original body. The clone
   state is now preserved and qualname references are updated.

-  Fix, tree cloning could fail because several nodes lacked
   ``getDetails`` implementations or finalization, unresolved function
   references were not supported, and the compile node expected a
   different source parameter name. The missing details and finalization
   were added, and package resource usage attempts use the resolved
   package name. Parent and variable-trace references are now also
   cleaned up for locals, key/value, and assignment nodes that can be
   finalized after cloning.

-  Fix, non-constant key/value pair nodes called a nonexistent method
   when checking for constant string keys, so mapping detection could
   fail. They now use ``isExpressionConstantStrRef``.

-  Fix, cloned function bodies did not keep variables owned by the
   cloned scope, including locals dictionary, class, module, and
   import-star variables, so cloned code could refer to the original
   scope. The variables are now cloned with the scope, and the missing
   setters and class frame details were added. Function flags,
   auto-release variables, ``needs_creation`` and ``needs_direct``,
   qualname setup and provider, and non-local declarations are now
   preserved, provider translations keep qualname providers and outline
   entry points pointed at the clones, and cloned outlines get unique
   temporary variable names. Exec locals closure variables are
   translated when cloning and unregistered from the closure set, and
   class body clones translate their qualname provider as well.

-  Fix, function inlining did not apply cloned-scope translations to
   parameters, temporaries, taken variables, closures, and auto-release
   variables, and release statements kept the old node type when a
   variable changed class. The translations are now applied and release
   statements replaced.

-  Fix, borrowed values used as call arguments or binary operation
   operands could be released by later arguments that rebind the source
   variable, leaving a dangling reference. Such values are now promoted
   to owned references when a later expression may write the variable.

-  Fix, error results from ``DICT_HAS_ITEM`` and ``HAS_ATTR_BOOL2`` were
   treated as "not found" in fromlist imports, loader post-load binding,
   ``eval``/``exec``, and dictionary updates, and the compact dictionary
   lookup could leave its result pointer uninitialized. The errors are
   now propagated, the result pointer is initialized, and parent module
   resolution releases its temporary reference.

-  Fix, class namespace lookups treated exceptions from custom mappings
   as a missing name. The checks now mark the access as potentially
   raising and emit the error exit.

-  Fix, ``os.path.isabs`` used as a value had no code generation
   dispatch, so compilation failed. It is now dispatched like the other
   ``os.path`` hard imports.

-  Fix, method calls through a custom ``__getattribute__`` invoked
   ``__get__`` again on the returned callable data descriptor, so the
   descriptor was not called. The ``tp_getattro`` result is now used
   directly, and attribute lookup errors are propagated.

-  Fix, assigning to a read-only attribute whose class has a descriptor
   reported that the object has no such attribute. It now reports that
   the attribute is read-only.

-  Fix, a function dictionary ``__module__`` lookup error was ignored
   and fell back to the module name. The error is now propagated.

-  Fix, generated ``os.path.join`` calls did not emit the call line
   number, kept the argument array in function scope, leaked the result,
   and always checked for errors. The line number is emitted, the array
   is scoped, the result is cleaned up, and the error check only happens
   when the call can raise.

-  Fix, a yield-from target without a ``throw`` attribute was treated as
   a failed throw instead of delegating into the generator, and other
   attribute lookup failures were ignored. A missing ``throw`` now
   delegates, and non-``AttributeError`` failures propagate.

-  Fix, calls through an uncertain class-scope locals dictionary
   evaluated arguments twice or in the wrong order when a later argument
   changed the shadowing. Such calls are now outlined, evaluating
   arguments once in source order, with a conditional for the locals
   dictionary lookup.

-  Fix, replacing a call to a just-created function with a direct call
   dropped side effects from defaults, keyword defaults, annotations,
   and type parameters. Those are now evaluated before the direct call,
   and preserved on the exception path.

-  Fix, the unhashable-key ``TypeError`` for dictionary displays
   evaluated keys and values in the wrong order and could drop side
   effects. Preceding pairs, the key, and its value are now evaluated in
   source order before the error is raised.

   .. code:: python

      {[]: 1}  # TypeError: unhashable type: 'list'

-  Fix, the three-argument ``type()`` call always set ``__module__``
   from the compile-time module name after class creation, overriding
   the frame globals or metaclass behavior. ``type_new`` now resolves it
   from the active frame globals, only falls back when no frame is
   active, and handles non-type metaclass results and lookup errors.

-  Fix, building replacement ``TypeError`` messages released the
   original exception state before reading type names, and replaced
   exception values were not released. Messages are now built first,
   values are released correctly, and generator exception matching uses
   direct subtype checks on Python 3.

-  Fix, ``TUPLE_COPY`` filled the copied tuple with ``PyList_SET_ITEM``,
   and the long sign helpers overwrote unrelated tag bits and missed
   setting the digit size when updating from a C long. Tuple items use
   ``PyTuple_SET_ITEM``, the sign is masked, and the digit size is set.

-  Fix, resolved and unresolved binary paths shared one cache slot,
   ``print`` newline calls used stdout instead of the requested file,
   and Python 2 class ``__name__`` assignment checked for a dictionary.
   The caches are separate, the requested file is used, and ``__name__``
   requires a string.

-  Fix, docstring removal replaced any first ``Constant`` body
   expression with an empty string, including ``None``. It now only
   clears string constants, leaving other constants untouched for
   compatibility.

-  Fix, boolean assignments did not release the value used, and boolean
   and cell targets overwrote their old reference. In-place operations
   also lost ownership for module variables and cleanup temporaries. Old
   values are now released before replacement, boolean and cell targets
   use ``Py_NewRef_IMMORTAL``, and in-place operands keep correct
   ownership.

-  **Python 3.14:** Fix, exception messages that name the type of a
   mistyped object used only the type name, while CPython 3.14 uses the
   fully qualified name. The complaint helpers now use
   ``Nuitka_PyType_GetFullyQualifiedName``, which includes the module
   for heap types outside ``builtins`` and ``__main__``.

-  **Python 3.14+:** Fix, template string interpolations asserted that
   no conversion was present, so ``!r``, ``!s``, and ``!a`` were not
   supported. The conversions are now mapped to the
   ``_PyInterpolation_Build`` codes, including format specifications and
   nested specifications.

-  **Python 3.14+:** Fix, template strings and interpolations were
   generated without ``withObjectCodeTemporaryAssignment``, so they did
   not work in boolean contexts and unused ones were not safely
   discarded. They now use the regular temporary assignment and cleanup.

-  **Python 3.4-3.7:** Fix, standalone mode did not provide a loader
   entry for ``multiprocessing.semaphore_tracker``, which these versions
   spawn instead of ``multiprocessing.resource_tracker``, so the tracker
   process could not start. The entry is now registered and used when
   the tracker module name matches.

-  **Python 3.4-3.7:** Fix, ``chr()`` used the Python 3.8+ argument
   conversion, so values outside the C ``int`` range gave the wrong
   errors there. It now converts to a C ``long`` first and reports
   ``OverflowError`` with CPython's messages for values above or below
   the C ``int`` range.

-  **Python 2:** Fix, ``chr()`` rejected float values on Python 2.6,
   where CPython truncates them. It now truncates them on 2.6, while 2.7
   continues to reject them.

-  **Python 3.10+:** Fix, the implicit ``staticmethod`` wrapping of
   ``__new__`` was applied only on Python 2, so compiled ``__new__``
   functions in class bodies were not treated like CPython's. It is now
   applied on Python 3.10 and later too, but not before 3.10, where
   ``staticmethod`` objects are not callable and ``enum`` calls
   ``__new__`` from the class namespace directly.

-  **Python 3.11:** Fix, invalid ``return``, ``break``, and ``continue``
   statements in ``except*`` blocks were not rejected, so invalid code
   compiled. They now raise CPython's ``SyntaxError`` when they escape
   the block, while nested functions, classes, and loops remain allowed.

-  **Python 3.12:** Fix, the ``long`` update helpers used
   ``Py_ABS(Py_SIZE())`` as the digit count, which no longer matches the
   digit count on Python 3.12, where it is packed into the object tag.
   They now use ``Nuitka_LongGetDigitSize``.

-  **Python 3.12+:** Fix, type aliases declared in nested generic
   functions could not be created, because the alias node used a
   variable reference for its name and claimed it could not raise. The
   written name is now passed as a constant and child expressions are
   evaluated for exceptions.

-  **Python 3.12.0:** Fix, a generator or coroutine closed before it was
   started was reported as closed by ``inspect.getgeneratorstate()`` and
   ``inspect.getcoroutinestate()``, while CPython 3.12.0 fails to clear
   the frame and reports it as created. The closed-before-start state is
   now tracked and reported like CPython.

-  **Python 3.11+:** Fix, ``except*`` re-raise detection compared the
   contained leaf exceptions, so re-raising a leaf exception and raising
   a new group that reused the same leaf were treated the same. The
   exception notes, traceback, cause, and context are now compared like
   CPython to distinguish actual re-raises.

-  **Python 3.15+:** Fix, ``async`` and ``await`` errors now use the
   Python 3.15 message formats, with fully qualified type names for
   ``__await__`` returning a coroutine or a non-iterator, and for
   awaiting a non-awaitable object, using the new
   ``SET_CURRENT_EXCEPTION_TYPE_COMPLAINT_QUALIFIED2`` helper, while
   keeping the Python 3.14 full compat and truncated type name handling.

-  **Python 3.15+:** Fix, call and class keyword argument errors now
   match Python 3.15. Calls with positional arguments use the generic
   "Value after * must be an iterable, not ..." message for the value
   after ``*``, non-string keyword names are reported after all mappings
   are merged so duplicate keyword errors take precedence, and class
   keywords use the CPython call helper in full compat mode so errors
   name ``__build_class__``.

-  **Python 3.12+:** Fix, ``importlib.resources.files`` used ``package``
   as its only argument name, while Python 3.12 renamed it to ``anchor``
   and kept a wrapper accepting ``package`` only until Python 3.15, so
   keyword calls were rejected or attributed to the wrong argument. The
   3.12 to 3.14 variant now accepts both names, the 3.15 variant only
   ``anchor``, and the generated version criteria were tightened.

-  **Python 3.12+:** Fix, type variable constraints were passed as the
   bound, so a constrained type variable had the tuple of constraints as
   its ``__bound__`` and no ``__constraints__``. Constraints are now
   passed separately when creating the type variable, with tests for
   function and class constraints, forward references, and lazy
   evaluation.

-  **Python 3.12+:** Fix, type alias, type variable, and deferred
   annotation scopes nested in class bodies resolved names against
   module globals rather than the class namespace, so forward references
   and class attributes shadowed at module level gave wrong results.
   Names are now looked up in the class namespace first with module
   globals as fallback, capturing the namespace before the class body
   runs and using the created class dictionary afterwards, with the
   prepared namespace as fallback when a metaclass returns a non-class.

-  **Python 3.14+:** Fix, the forkserver launcher kept its own ``-c``
   invocation in ``sys.argv``, and when no main path was passed the
   forked children executed the main module again. The parent process
   arguments are now passed through, the launcher options are removed
   from ``sys.argv``, and ``__parents_main__`` is pre-loaded as
   ``__main__`` when no main path is given.

-  **Python 2:** Fix, ``str.translate`` and ``unicode.translate`` did
   not accept the optional ``delete`` argument, since the specialized
   nodes used a single argument spec for all versions. The specs are now
   split by Python version, and the Python 2 variant passes the
   ``delete`` argument.

-  **Python 3.13+:** Fix, the built-in ``eval``, ``exec``, ``locals``,
   ``vars``, and ``dir`` used CPython's frame locals proxy, which
   requires an exact frame object and fails for compiled frames. The
   builtins are now replaced with versions that supply globals and
   locals from compiled frames, installed after global constants and
   before module constants, with tests for indirect calls.

-  **Python 3.10+:** Fix, class patterns looked up each keyword
   attribute twice, because a separate existence check ran before
   ``MATCH_CLASS_ARGS``, which already checks keyword attributes and
   returns ``None`` when one is missing. The redundant lookup was
   removed.

-  **Python 3.14:** Fix, CPython 3.14 gives ``_PyObject_GC_TRACK`` and
   ``_PyObject_GC_UNTRACK`` file and line arguments, so headers that
   still called them bypassed Nuitka's replacements. The macros are now
   redirected to the Nuitka versions where CPython uses this signature.

-  **Python 2:** Fix, the ``long`` specialization used the ``int``
   parameter spec and an ``int`` constant, and the comparison helpers
   converted the left ``int`` operand instead of the right one. It now
   uses the ``long`` spec and constant, and the correct operand is
   converted.

-  **Python 2:** Fix, hashing of ``long`` values did not convert them to
   text, and booleans were not handled at all, so cache key generation
   could fail. ``long`` values are now converted to text, and booleans
   are hashed distinctly.

-  **Python 3.13:** Fix, frame clearing and GC traversal treated locals
   as owned even when the frame's locals pointer did not point at its
   own storage, so references from unowned locals could be traversed and
   released. Ownership is now checked before releasing or traversing
   locals.

-  **Python 3.14+:** Fix, writes of non-exact integers to dual-typed
   locals in the frame locals proxy were accepted, and the previous
   value was released before taking the new reference. Such writes now
   raise ``RuntimeError``, and the new reference is taken first.

-  **Python 3.13+:** Fix, ``locals()`` in optimized scopes returned the
   live dictionary, while PEP 667 makes it return a fresh snapshot. The
   locals copy node is now used there.

-  **Python 3.5+:** Fix, ``async for`` over values that are not async
   iterable did not raise the proper ``TypeError`` and could lose side
   effects when the check was decided at compile time. It now raises
   ``TypeError``, preserves side effects, and uses a separate slot for
   the async iterator minimum length.

-  **Python 2:** Fix, print statements with a value that had side
   effects failed to compile, because the side effects were not split
   into separate statements before replacing the print value. They are
   now split and the statement compiles.

-  **Python3:** Fix, compiled calls raised assertions or wrong messages
   for duplicate keyword arguments and non-string keyword names. They
   now raise ``TypeError`` like CPython in full compat mode, covering
   compiled functions, vectorcall, methods, and ``functools.partial``.

-  **Python 3.8+:** Fix, direct compiled function and method calls did
   not track recursion depth, so deep recursion could overflow the C
   stack instead of raising ``RecursionError``. Method calls now use the
   small stack, vectorcalls without keywords have a fast path, and
   keyword vectorcalls pass the argument offset.

-  **Python 3.9+:** Fix, formatting the abstract class instantiation
   error computed the method count after releasing the sorted method
   list, causing a use-after-free, and the message pluralization and
   wording did not match Python 3.9+ and 3.12+. The count is computed
   before release and the message matches CPython.

-  **Python 3.12+:** Fix, the import blocker used by import detection
   only implemented ``find_module``, which Python 3.12+ no longer
   consults, so modules that failed detection could be imported later.
   It now implements ``find_spec`` and keeps failed modules failed.

-  **Python3:** Fix, ``all`` and ``any`` on constant ranges computed
   wrong results for empty, negative, and negative-step ranges because
   range length and indexed values were simulated by iteration. They are
   now computed directly, with side-effecting bounds preserved.

-  **Python 3.13+:** Fix, class code objects and ``__firstlineno__``
   used the class line instead of the first decorator line, so they now
   match CPython.

-  **Python 2:** Fix, project variable keys were validated with
   ``str.isidentifier``, which does not exist on Python 2, so
   ``nuitka-project-set`` failed there. The shared
   ``isPythonIdentifier`` helper is now used.

-  **Python 2:** Fix, ``hasattr`` only suppressed ``AttributeError``,
   while CPython suppresses all exceptions from the attribute access. It
   now suppresses all exceptions on Python 2 and still only
   ``AttributeError`` on Python 3.

-  **Python3:** Fix, keyword-only defaults were resolved separately in
   each argument parser, and errors from keyword default dictionary
   lookups were ignored. The resolution is now shared, and lookup errors
   propagate.

-  **Python3:** Fix, keyword argument name comparisons that raised
   ``__eq__`` were treated as unmatched, hiding the exception. Errors
   now propagate for plain, star-dict, keyword-only, vectorcall, and
   ``eval`` calls.

-  **Python 3.6+:** Fix, ``throw()`` and ``asend().throw()`` did not
   pass the close-on-``GeneratorExit`` flag like CPython, so
   ``aclose()`` and nested coroutines could fail to close yield-from
   targets. The flag is now passed, exception clearing uses the shared
   helpers for ``StopIteration`` and ``GeneratorExit``, and the obsolete
   closing assertion was removed.

-  **Python 3.6+:** Fix, ``__init_subclass__`` and ``__class_getitem__``
   were always wrapped in ``classmethod``, even when decorated with
   ``staticmethod``, an explicit ``classmethod``, or a descriptor. They
   are now wrapped only when the final class dict entry is a plain
   function.

-  **Python 3.8+:** Fix, ``yield`` inside list, set, and dict
   comprehensions and directly in class bodies was accepted in some
   cases. It is now rejected with CPython's ``SyntaxError`` wording and
   source location, including comprehensions wrapped in outline
   functions.

-  **Python 3.10+:** Fix, the pattern matching argument count
   ``TypeError`` swapped the maximum allowed and actual counts and
   formatted ``Py_ssize_t`` with ``%d``. The counts are in the right
   order and use ``%zd``.

-  **Python 3.11+:** Fix, function body kind detection did not inspect
   comprehension elements, targets, or all generators, so nested
   ``await`` and ``async for`` inside generator expressions were missed.
   They are now inspected, and the body is marked asynchronous.

-  **Python 3.13:** Fix, freezing the GC during compilation corrupted
   object state on CPython 3.13.0 free-threaded builds. Freezing is
   skipped for that build, and the collector is unfrozen before
   finalization to avoid Python 3.11 debug build assertions.

-  **Python 3.13+:** Fix, ``update()`` and ``|=`` on the frame locals
   proxy only accepted dictionaries and proxy instances and used
   ``items()``, so dict subclasses with overridden ``items()`` or
   general mappings behaved incorrectly. General mappings and other
   proxies are now accepted via ``keys()`` and ``__getitem__``, and
   self-updates and mutation during iteration are handled.

-  **Python 3.13+:** Fix, defaults for ``TypeVar``, ``TypeVarTuple``,
   and ``ParamSpec`` were evaluated eagerly and passed as values, so
   forward references and lazy default evaluation failed. Deferred
   evaluation functions are now built, including starred
   ``TypeVarTuple`` unpacking, and passed through type aliases and
   runtime type parameter objects.

-  **Python 3.15:** Fix, ``bytes.replace`` did not mark ``old`` and
   ``new`` as positional-only starting with Python 3.15. The specs now
   match, and calls with those keywords are rejected.

-  **Python 3.15:** Fix, dictionary unpacking in displays and
   comprehensions used the generic update path, giving wrong
   ``TypeError`` messages for non-mapping and non-iterable keys, and did
   not support the Python 3.15 ``DictComp(key=..., value=None)``
   representation for ``**`` in comprehensions. A dedicated unpack path
   now emits version-appropriate messages and handles both forms.

-  **Python 3.12+:** Fix, constants were classified as immortal merely
   by being immutable, including the GC-tracked ``ExceptionGroup`` heap
   type, and ``sys.version_info`` was treated as immortal. Constants are
   now tracked as guaranteed immortal, known mutable, or unknown, and
   generic constant returns only use constants that are certainly
   immortal.

-  **Python 3.12+:** Fix, the caught exception type extracted the
   exception instance instead of its type. It now uses
   ``Py_TYPE(exception_value)``, matching CPython's exception state.

-  **Python 3.7+:** Fix, class subscription used separate constant and
   runtime paths, so ``__class_getitem__`` set to ``None``,
   non-callables, descriptors, and metaclass attribute errors behaved
   differently. Both paths now share one helper with version-appropriate
   errors.

   .. code:: python

      class C:
          __class_getitem__ = None

      C[int]  # Python 3.11+: TypeError: type 'C' is not subscriptable

-  **Python 3.5+:** Fix, assigning to ``cr_frame`` raised the generator
   attribute message ``gi_frame is not writable``. It now names
   ``cr_frame``.

-  **Python 2:** Fix, list extension used the Python 3 length hint API
   and mishandled failing hints. It now uses the Python 2 private API,
   reports a missing exception as ``SystemError``, and only resizes for
   positive hints.

-  **Python 3.12+:** Fix, ``TypeAliasType`` instances created in
   compiled code got the wrong ``__module__``, because ``typing``
   derives it from the caller frame's function object. Compiled caller
   frames now get a temporary function object, and ``TypeAliasType`` is
   included in the patched typing types.

   .. code:: python

      from typing import TypeAliasType

      Alias = TypeAliasType("Alias", int)
      print(Alias.__module__)  # the module that defines Alias

-  **Standalone:** Fix, symlinks to shared libraries, e.g. versioned
   aliases like ``libfoo.so`` pointing to ``libfoo.so.1.2``, were copied
   as separate regular files, which could load duplicate library state.
   Symlinks are now preserved, with their targets copied first, and
   macOS binary path fixing is skipped for the link itself.

-  **Standalone:** Fix, the loader's ``find_spec`` raised the excluded
   module import error instead of returning ``None``, so availability
   probes like ``importlib.util.find_spec`` did not behave like for
   missing modules. It now returns ``None`` for excluded modules, and
   only the actual import attempt raises.

-  **Standalone:** Fix, when DLLs with the same name were found in
   different locations, the first one won regardless of whether it came
   from the Python installation or the system. DLL paths are now
   classified as inside, VC redist, or system, and copies from the
   Python installation and program directories are preferred over system
   ones.

-  **Standalone:** Fix, Python allocators were captured before
   interpreter initialization, so allocator settings from the
   environment were not respected, and hook allocator contexts were
   cached after they became invalid. The allocators are now captured
   after initialization, hook allocators are routed through the Python
   API, and standalone mode ignores ``PYTHONMALLOC``,
   ``PYTHONTRACEMALLOC``, ``PYTHONDEVMODE``, and ``PYTHON_GIL`` from the
   environment. The free allocator is now captured for all Python
   versions, not only free-threaded builds.

-  **Standalone:** Fix, a failing ``ldd`` call was ignored and
   dependency detection continued with incomplete output. The exit code
   is now checked and the error output reported.

-  **Standalone:** Fix, the ``{PROGRAM_DIR}`` template expansion on
   non-Windows started its backwards directory scan at the terminating
   NUL byte instead of the last character, so the value expanded
   incorrectly. The scan now starts one character earlier.

-  **Standalone:** Fix, scanning a package path for extension modules
   did not handle missing parent modules or ``__path__``, leaked the
   path, filenames, and stored extension module references, and kept
   scanning after a match. Missing parents now count as not found,
   references are released, and scanning stops at the first matching
   extension module.

-  **Standalone:** Fix, a reentrant fixed import during extension module
   initialization saw the loader placeholder instead of the real module
   in ``sys.modules``. Reentrant imports of the owning thread now use
   the real module. Internal loader modules stay registered when their
   execution fails, so reentrant imports can still find them.

-  **Standalone:** Fix, the ``ldd`` cache was keyed only by DLL name
   even though results depend on the package and original directory, and
   dependency cycles could recurse endlessly. The cache key now includes
   package and directory, visited DLLs are tracked, and the Python
   executable is resolved with ``os.path.realpath()``.

-  **Standalone:** Fix, storing the JIT source dictionary in the
   builtins module leaked the dictionary reference. It is now released
   after storing, and the assignment is checked in debug mode.

-  **Plugins:** Fix, the onefile compression warning of the ``upx``
   plugin checked the ``isOnefileMode`` function object instead of
   calling it, so the warning was never effective. The check now calls
   it.

-  **Plugins:** Fix, the ``source-inclusion`` probe did not record
   source files loaded by child processes. It now injects a generated
   ``sitecustomize`` module that writes each record immediately, so
   records from worker processes survive even when they are killed, and
   conflicting records for a module are reported as an error.

-  **Plugins:** Fix, the ``PyQt5`` and ``PyQt6`` slot decorators forced
   slot methods to remain uncompiled, and the PyQt5 plugin only applied
   in standalone mode, so decorated slots were not real Python methods
   and signal connections, disconnections, and ``QTimer.singleShot``
   could reject them or not track the receiver lifetime. Slots are now
   compiled, with runtime wrappers that expose decorated methods as real
   Python methods and convert compiled methods for signal
   ``connect``/``disconnect`` and timers while preserving receiver
   lifetime tracking. Accelerated builds get the support too.

-  **Plugins:** Fix, plugin decisions for docstrings and assertions were
   only applied through the global Python flags when building trees and
   resolving ``__debug__``, so per-module anti-bloat configuration for
   docstrings and assertions had no effect there. The module's decisions
   are now used when extracting docstrings and creating builtin
   references, and standard library modules always drop docstrings.

-  **Plugins:** Fix, DLL configuration entries with a ``relative_to``
   module or relative destination paths failed when that module was not
   available, instead of being ignored. Missing modules are now
   tolerated when resolving destination paths, and no entry is created
   then.

-  **Plugins:** Fix, a plugin decision of ``never`` for recompiling
   extension modules could be overridden by later plugin decisions or
   the command line source preference. It is now cached and returned
   immediately.

-  **Plugins:** Fix, the ``gi`` plugin only patched one quote style of
   PyGObject's ``DynamicImporter`` setup, and included platform specific
   ``Gio``/``GLib`` typelib files without their generated virtual module
   imports. Both quote styles are now patched, and the platform
   namespaces are included through the virtual module imports.

-  **Plugins:** Fix, preprocessor symbols were cached globally across
   onefile and backend builds, although plugins can provide different
   symbols for each. The cache is now keyed by the build kind.

-  **Plugins:** Fix, the help text of ``--noinclude-qt-translations``
   described the option as including Qt translations, although it
   excludes them. The help text now describes the exclusion.

-  **Plugins:** Fix, conflict handling treated two negative dependency
   or missing DLL decisions as conflicting instead of only an opposite
   decision, and short option conflicts were detected by testing the
   whole short option list rather than membership. Conflicting decisions
   now require opposite values, short options are compared correctly,
   and unhandled plugin option conflicts are reported.

-  **Plugins:** Fix, plugin conditions for ``arch_x86``, ``arch_amd64``,
   and ``arch_arm64`` only recognized one spelling each. They now accept
   common aliases such as ``i386``/``i686``, ``amd64``, and ``aarch64``.

-  **Plugins:** Fix, a stale or incompatible ``setuptools`` installation
   raising ``SyntaxError`` during ``pkg_resources`` import aborted
   compilation. It now counts as unavailable.

-  **Plugins:** Fix, configuration ``when`` expressions were evaluated
   even for entries that did not configure the requested item, recording
   plugin influences that were not real. They are now only evaluated for
   matching entries.

-  **Plugins:** Fix, JIT-generated functions were compiled with
   ``<string>`` and without the module's future flags, so kernel
   compilers could not read or parse their source. They now use the
   module filename and future flags, and plugin docstring decisions are
   applied.

-  **Plugins:** Fix, permission error handling for DLL and data file
   scans imported the built-in ``PermissionError``, which does not exist
   on Python 2. It is now imported from the compatibility module.

-  **Plugins:** Fix, a partially removed tkinter installation that
   imports without ``TkVersion`` now counts as unavailable instead of
   failing compilation.

-  **Plugins:** Fix, merging duplicate YAML configuration sections
   replaced list entries instead of appending them, did not copy list or
   dictionary sections, and did not recheck sections after merging,
   while mismatched section types could be silently merged as
   dictionaries. Lists and dictionaries are now copied, list entries
   append, sections are rechecked, the configuration module is passed
   through expression evaluation, and mismatched types are rejected.

-  **Plugins:** Fix, variable configurations were numbered from zero
   while constants started at one, so runtime information cache names
   were not stable. They now start at one.

-  **Plugins:** Fix, Qt plugin handling only checked the system
   ``patchelf`` and aborted for versions 0.10 and 0.11, which are known
   to corrupt Qt plugin metadata when rewriting the RPATH. A
   ``patchelf`` version 0.12 or newer is now downloaded into the private
   pip space when the system one is missing or unsuitable, and used for
   all RPATH changes, with the broken 0.18.0 release rejected outside
   distributions that have a fixed build. The check only runs in
   standalone mode, and binary-only private pip packages are now located
   through their metadata, since ``patchelf`` installs no module.

-  **Windows:** Fix, removing a directory tree with links on Python
   before 3.8 followed junctions and symlinks and deleted the contents
   of their target directories instead of only the links, which could
   lose unrelated files, e.g. of the Python installation. Links are now
   never followed, and a link given to ``removeDirectory`` itself is
   removed safely too.

-  **Windows:** Fix, for virtual environments of uninstalled self
   compiled Python, the DLLs next to the base executable were not
   scanned, since only the ``sys.executable`` directory and the system
   prefix were used. The directory of the system prefix executable is
   now included as well.

-  **Windows:** Fix, some Python installations failed in accelerated
   mode when the Python DLL was only found through the system search
   path, because extension modules could not be located. The exact
   ``sys.path`` is now passed in ``NUITKA_PYTHONPATH`` for execution
   when no launcher script is created.

-  **Windows:** Fix, MinGW64 and Zig builds for 64-bit Python before 3.8
   used the wrong ``long double`` ABI, and before 3.12 missed
   ``MS_WIN64``. The flags now match the MSVC ABI, and function pointer
   casts use unions to avoid debug build warnings.

-  **Windows:** Fix, ``getFileMode`` returned 0 for missing files, while
   the POSIX implementation returns -1, so callers such as
   ``isExecutableFile`` could treat a missing file as existing. It now
   checks ``GetFileAttributesW`` and returns -1 for invalid attributes.

-  **Windows:** Fix, the standalone loader used ``.pyd`` as the filename
   suffix for extension modules, so extension modules of debug Python
   builds, which use ``_d.pyd``, could not be found. The suffix now
   matches the freezer and uses ``_d.pyd`` for debug builds.

-  **Windows:** Fix, Windows error messages used the ANSI
   ``FormatMessage`` and formatted error codes as signed, which could
   lose or garble non-ASCII system messages. Wide character
   ``FormatMessageW`` is now used, with unsigned error codes and an
   unknown-message fallback.

-  **Windows:** Fix, Windows resource reading used missing ctypes
   signatures and did not always free loaded libraries, and version
   resources used the wrong structure version, 16-bit header fields,
   string lengths, and padding. The signatures and resource names are
   now correct, libraries are freed, and version info fields are written
   correctly.

-  **Windows:** Fix, clcache released its mutex even when it was not
   acquired, did not capture and print compiler output consistently when
   ``CLCACHE_DISABLE`` was set, and modified the caller environment. The
   mutex is only released when acquired, output is captured and printed
   consistently, and the environment is copied before modification.

-  **Windows:** Fix, the NSIS installer embedded the whole icon group
   and rejected non-ICO images, so ``--windows-icon-from-ico`` with a
   PNG or an icon index produced a broken installer. Non-ICO icons are
   now converted to ICO, and the icon index is stripped because NSIS
   cannot apply it.

-  **Windows:** Fix, ``nuitka-run.cmd`` relied on a quoted invocation of
   ``nuitka.cmd`` that did not reliably find Python. It now locates
   ``python.exe`` next to the launcher or its parent directory, like
   ``nuitka.cmd``.

-  **Windows:** Fix, conda DLL search paths were only detected for the
   conda base installation, not for virtual environments created from
   it, and ``Library/bin`` was missing from the scan directories. The
   conda base prefix is now detected through the system prefix, and
   ``Library/bin`` is included for DLL scanning.

-  **Windows:** Fix, executing a compiled binary with ``--run`` used a
   bare name, which Windows does not search in the current directory
   when ``NoDefaultCurrentDirectoryInExePath`` is set. Bare names now
   get an explicit current-directory prefix.

-  **Windows:** Fix, generated launch scripts quoted ``set`` assignments
   incorrectly, and batch files with arguments or parentheses were not
   executed reliably. ``set`` values are now quoted, bare batch paths
   get an explicit current-directory prefix, and batch files run through
   ``cmd.exe /d /s /c`` with an outer quoted command.

-  **Windows:** Fix, path comparisons relied on ``os.path.normcase``,
   which is a no-op on macOS and MSYS2 POSIX Python despite
   case-insensitive file systems, and import scanning used a separate
   case-sensitivity decision. Added ``isCaseInsensitiveOS()`` and
   normalized casing for comparisons and import scans.

-  **Windows:** Fix, drive path restoration could turn a UNC path into a
   drive path when the share root was only a name prefix, and drive
   roots without trailing separators were mishandled. Restoration now
   checks the share root as an actual prefix, and drive splitting uses
   ``ntpath`` for MSYS2 compatibility.

-  **macOS:** Fix, DMG creation converted the source icon again instead
   of reusing the app bundle's actual ``.icns`` file, and an app bundle
   without external files was passed directly to ``create-dmg``, which
   flattened the bundle into the volume root. The bundle icon is now
   remembered and reused for the volume icon, and the bundle and
   external files are staged so the bundle stays intact.

-  **macOS:** Fix, the ``.dylibs`` directory next to a package was only
   added when the package directory existed, not the ``.dylibs``
   directory itself, and an unsupported DLL configuration did not stop
   after reporting it. The actual ``.dylibs`` directory is now checked,
   and the unsupported configuration returns immediately.

-  **macOS:** Fix, dependencies that referenced a library with an ABI
   suffix were resolved with the specific suffix slice instead of the
   ABI suffix, so the actual extension module file was not found and
   left unresolved. The correct suffix is now replaced.

-  **macOS:** Fix, the generated console mode wrapper script started
   with an unwanted blank line. The template now uses a backslash line
   continuation.

-  **macOS:** Fix, architecture-specific versioned dylibs such as
   ``libgcc_s_x86_64.1.dylib`` were not detected, because only the
   version suffix was considered. Architecture-suffixed variants are now
   checked before the version suffix.

-  **macOS:** Fix, accepted missing macOS dependencies were handled by
   raising and catching ``NuitkaForbiddenDLLEncounter``. Accepted
   dependencies are now skipped directly, while Qt plugin private
   dependencies are still excluded.

-  **macOS:** Fix, DLL detection cached results without the package
   rpath state, later binary fixups could get a different result than
   the copy step, and package rpaths were keyed by string. The cache key
   includes the rpath snapshot, the first result is reused for fixups,
   and rpaths are keyed by ``ModuleName``.

-  **Linux:** Fix, an explicitly given Linux installer output filename
   had its extension changed to ``.AppImage`` again, so a custom name
   could be altered. The given filename is now used as-is, and only the
   default output gets the ``.AppImage`` extension.

-  **Compatibility:** Fix, a relative import whose level exceeded the
   package depth was resolved to a parent package that was not there,
   instead of giving a not found result. It now stops at the top-level
   package, and this also applies when a package is compiled as a
   module, where the runtime parent package is not known at compile
   time.

-  **Compatibility:** Fix, assignments and deletions of ``__debug__``
   were not diagnosed as ``SyntaxError`` in all places, e.g. in named
   expressions, imports, function arguments, class keywords, type
   aliases, pattern matching, and function and class names. They now
   raise the same ``SyntaxError`` as the corresponding Python version,
   with its version-specific exceptions respected.

-  **Compatibility:** Fix, ``list.insert`` considered non-constant index
   values unable to raise and constant ones able to raise, which is the
   reverse of the actual behavior, so a ``float`` or ``None`` index went
   unchecked and later gave a ``SystemError``, and its ``TypeError``
   message lacked "object". Before Python 3.10, a ``float`` index now
   gives the argument parsing error like CPython. The ``insert``
   operation now raises ``OverflowError`` for index values too large for
   ``Py_ssize_t``, ``list.index`` clamps start and stop values like
   CPython, and ``__index__`` errors other than ``TypeError`` propagate.

-  **Compatibility:** Fix, more number operation corner cases, including
   in-place ``float **= nan`` returning the right operand without taking
   a reference, so objects still in use could be freed, ``2.0 ** inf``
   and ``0.0 ** -inf`` giving ``0.0`` instead of ``inf``, float floor
   division with a negative divisor using the dividend sign, and Python3
   float power with a negative base and fractional exponent raising
   ``ValueError`` instead of giving a complex result. Python2 in-place
   complex power now delegates to ``PyNumber_InPlacePower``, which
   handles the coercion that the generic helper path did not. Sequence
   repeat factors at the ``Py_ssize_t`` boundaries are now handled, and
   the type shapes of power operations include the possible results and
   exceptions.

   .. code:: python

      print(2.0 ** float("inf"))
      print(0.0 ** -float("inf"))
      print(1.0 // -2.5)
      print((-1.0) ** 0.5)

      # 4.3: 0.0, 0.0, -0.0, ValueError
      # 4.4: inf, inf, -1.0, (6.123233995736766e-17+1j)

-  **Compatibility:** Fix, type shapes disagreed with CPython for some
   operations: ``bytes + bytearray`` was considered ``bytearray``
   instead of ``bytes``, ``type < type`` on Python3 was considered
   unable to raise although metaclasses can overload it, ``int()``,
   ``long()``, and ``float()`` of ``bytearray`` were rejected as
   impossible at compile time, and ``None | type`` on Python 3.10+ was
   rejected instead of producing a ``types.UnionType``.

-  **Compatibility:** Fix, compilation of some ``enumerate`` and ``zip``
   calls failed because calls known not to raise still jumped to an
   exception exit the function did not have. ``needs_check`` is now
   passed from ``mayRaiseException``, ``enumerate`` start values and
   ``zip`` strict truth checks are considered potentially raising, and
   ``mayRaiseExceptionIndex`` and ``mayRaiseExceptionIter`` shape
   methods were added.

-  **Compatibility:** Fix, ``next`` with a default value crashed for
   values that are not iterators. It now checks ``HAS_ITERNEXT`` and
   raises CPython's ``TypeError``, and uses the optimized iterator path
   when the value is known to be an iterator.

-  **Compatibility:** Fix, the keyword argument specs of some built-in
   methods were wrong: ``dict.get``, ``pop``, ``setdefault``,
   ``fromkeys``, and Python2 ``has_key`` accepted keyword arguments that
   CPython rejects, while ``str.replace`` on Python 3.13+ now allows
   ``count`` as a keyword, and ``bytes.translate`` on Python 3.6+ allows
   ``delete`` as a keyword, with the other arguments remaining
   positional-only. The positional-only argument error in ``matchCall``
   now gives CPython's "takes at least N positional arguments" message.

-  **Compatibility:** Fix, truth checks of comparison results converted
   ``CHECK_IF_TRUE`` to ``nuitka_bool`` with a ternary, so an exception
   raised by ``__bool__`` was silently turned into false.
   ``CHECK_IF_TRUE_NBOOL`` now preserves the exception indicator, and
   the comparison and binary operation helpers use it, so e.g. a
   comparison yielding an object whose ``__bool__`` raises now
   propagates the exception.

   .. code:: python

      class BadBool:
          def __bool__(self):
              raise ValueError("no truth value")


      class Comparable:
          def __eq__(self, other):
              return BadBool()


      [Comparable()] == [Comparable()]  # now raises ValueError

-  **Compatibility:** Fix, when a module replaced itself in
   ``sys.modules`` while executing, the loader used the replacement for
   the load state too, so compiled code's frame globals became the
   replacement, which may lack ``__builtins__``. The executed module is
   now kept in the load state, and only the importer receives the
   replacement.

-  **Compatibility:** Fix, class base ``__mro_entries__`` results were
   extended directly, so a non-tuple result was accepted or failed
   differently. The result is now stored in a temporary and checked to
   be a tuple in full compat mode, raising ``TypeError`` like CPython.

-  **Compatibility:** Fix, ``super()`` with deleted implicit arguments
   compiled a reference to a variable without a value instead of raising
   CPython's ``RuntimeError``, e.g. "super(): empty __class__ cell" or
   "super(): arg[0] deleted". These errors are now raised when the
   traces show the arguments are unset, and full compat mode also
   observes a dynamically shadowed ``super`` in the module namespace.

-  **Compatibility:** Fix, variable deletions in full compat mode did
   not update the line number before generating the deletion, so errors
   raised by ``del`` reported the line of the previous statement. The
   line number is now updated first.

-  **Compatibility:** Fix, resuming a generator did not check for
   pending calls and signals, so a ``KeyboardInterrupt`` was delivered
   later in the caller instead of at the ``yield`` expression like
   CPython's ``RESUME`` instruction. The check now happens when the
   generator is resumed, excluding ``throw`` into the generator, which
   already has an exception set.

-  **Compatibility:** Fix, ``eval``, ``exec``, and ``execfile``
   evaluated the globals and locals arguments before the source code or
   filename, so function calls and other side effects in expressions
   like ``eval(source(), globals())`` happened out of order. The source
   is now stored in a temporary variable first, preserving CPython's
   evaluation order.

-  **Compatibility:** Fix, modules demoted to bytecode used their
   original filename when the file reference mode was not ``original``,
   so tracebacks and code objects did not match the requested file
   reference choice. The runtime filename is now used for demoted
   modules in those modes.

-  **Compatibility:** Fix, a class dictionary could be propagated to a
   temporary variable while a locals reference in a conditional branch
   was still undecided, so the class namespace was no longer available
   at run time. The propagation is now prevented for such references,
   and branch trace collection updates mark escaped locals.

-  **Compatibility:** Fix, class body lookups could not distinguish
   class namespace names from enclosing function locals when the locals
   were assigned later in the function, because the bindings were only
   known after visiting the assignments. Names bound by assignments and
   deletions are now registered while building the tree, with
   ``nonlocal`` declarations checked before they are consumed, and
   function variable assignment prefers provided variables over taken
   ones.

-  **Compatibility:** Fix, on non-Windows systems a closed standard
   input was replaced with ``/dev/null``, while CPython leaves
   ``sys.stdin`` as ``None`` when file descriptor 0 is closed. The
   replacement is now skipped for ``stdin`` on POSIX, preserving child
   process behavior that e.g. multiprocessing relies on.

-  **Compatibility:** Fix, built-in parameter specs could not express a
   Python visible keyword that differs from the internal argument name,
   so ``os.path.isdir`` on Windows with Python 3.12.0 rejected its
   ``path`` keyword, while that version used it before the rename to
   ``s``. Keyword aliases are now supported for built-in specs, and the
   alias is used for the platform dependent argument name.

-  **Compatibility:** Fix, a value read from a variable could be used as
   a borrowed reference while generating an expression, and a later
   write to the same variable, e.g. by a walrus assignment, released it
   before the expression used it. Borrowed references are now tracked
   and a reference is taken before such writes, with the C type property
   ``holdsObjectReference`` handling dual and non-reference-counted
   types. Tracking now also covers slices, operations, call arguments,
   and dictionary keys.

   .. code:: python

      value = "".join(["a"] * 1000)
      other = value + (value := "b")

      # 4.4rc6: the string could be released before the addition
      # 4.4rc7: the value stays alive until the expression is done

-  **Compatibility:** Fix, slices were always considered unhashable,
   although Python 3.12+ slices are hashable when their components are.
   Slice hashability now follows the components, ranges, unions, generic
   aliases, and anonymous values are handled in constant hashability
   checks, ``sys.version_info`` is hashed on Python 2.7, where it is a
   struct sequence rather than a tuple, and the bitwise, matrix
   multiplication, and bytearray modulo shape tables were corrected.

-  **Compatibility:** Fix, ``with`` and ``async with`` looked up
   ``__enter__``/``__aenter__`` before ``__exit__``/``__aexit__`` and
   could call the enter method even when the exit lookup failed. Both
   special methods are now looked up first, with the version-specific
   order for Python 3.6+, 3.9+, and 3.14, and enter is not called if the
   exit lookup fails.

-  **Compatibility:** Fix, the text constructor with ``encoding`` or
   ``errors`` but no object did not validate those arguments and failed
   instead of returning an empty string. It now validates them and
   returns an empty string like CPython.

-  **Compatibility:** Fix, ``float()`` and membership tests used the
   wrong CPython error messages on some versions and lost argument side
   effects when raising. The messages now match the Python version, side
   effects are preserved, and exception template placeholders are
   validated.

-  **Compatibility:** Fix, unhashable keys suppressed exceptions for
   ``dict.get`` and ``dict.pop``, and ``dict.clear()`` did not
   invalidate knowledge or preserve finalizer side effects. The
   operations now raise correctly, and ``dict.clear()`` invalidates
   dictionary knowledge with control flow escaping.

-  **Compatibility:** Fix, ``list.count`` was treated as unable to raise
   and as having no side effects, so a dropped result lost exceptions
   and comparison side effects. It is now treated as able to raise and
   run arbitrary comparison code.

-  **Compatibility:** Fix, more type shape differences with CPython
   remained for loop alternative comparisons, ``str``/``unicode`` binary
   operations, and ``not`` on non-bool comparison results. The shapes
   were corrected, and ``not`` now leaves non-bool results to runtime
   truth testing.

-  **Compatibility:** Fix, star argument iterability checks looked up
   ``__iter__`` and ``__getitem__`` attributes, which a custom
   ``__getattribute__`` could hide. The checks now inspect type slots,
   so iterable objects remain iterable.

   .. code:: python

      class HiddenIter:
          def __iter__(self):
              return iter((1, 2))

          def __getattribute__(self, name):
              if name == "__iter__":
                  raise AttributeError(name)
              return object.__getattribute__(self, name)

      print([*HiddenIter()])  # [1, 2]

-  **Debugging:** Fix, on Windows, the PDB file of an unstripped target
   was left in the build directory after moving the executable, so it
   was lost. It is now moved next to the final binary, and the ``.pdb``
   suffix is cleaned up with the other intermediate files.

-  **Debugging:** Fix, the mapping length helper asserted that
   ``mp_length()`` did not raise or return a negative value, hiding the
   original error. Raising and negative results now propagate, so
   ``len()`` and iteration report the real exception.

   .. code:: python

      class BadLen(dict):
          def __len__(self):
              return -1

      len(BadLen())  # ValueError: __len__() should return >= 0

-  **Debugging:** Fix, debug checks for compiled types compared
   ``tp_subclasses`` against the wrong base field, a ``type_params``
   setter checked ``self`` twice, and frame debug output used the
   compiled frame printer. The assertions and setter now check the right
   values.

-  **Cache:** Fix, the bytecode cache did not restore whether a module
   usage source reference was internal, so warm-cache compilation
   reports could differ from cold-cache ones. The cache format now
   stores and restores that flag.

-  **Onefile:** Fix, the splash screen was only shown when the payload
   was compressed, although the option is independent of compression. It
   is now shown whenever it is enabled.

-  **Onefile:** Fix, payload file sizes were truncated to 32 bits on
   Windows, and checksums could not handle files larger than 32-bit
   sizes. Added ``calcCRC32With64BitSize()``, used ``GetFileSizeEx()``,
   and handled zero-sized files without failing memory mapping.

-  **Onefile:** Fix, the Posix child wait loop converted milliseconds to
   nanoseconds with ``* 1000``, so grace timeouts expired a thousand
   times too early. It now uses ``* 1000000L``.

-  **Scons:** Fix, the exit code of a Scons build did not distinguish
   signal termination, because ``os.WEXITSTATUS`` was used
   unconditionally. Signal exits now report the negative signal number.

-  **Scons:** Fix, MSVC builds with Python 2.6 headers warned about
   C4273 from the declarations of ``acosh``, ``asinh``, ``atanh``, and
   ``log1p``. That warning is now disabled for this combination.

-  **Scons:** Fix, the ``-Wc23-extensions`` diagnostic pragma was
   emitted for all resource modes and all Clang versions, so older Clang
   could fail on the unknown warning group. It is now emitted only for
   the ``#embed`` resource mode and Clang 19 or later.

-  **Scons:** Fix, constant blob filenames in generated code used
   backslashes, and the MinGW symbol name got a leading underscore on
   all architectures, so 64-bit MinGW builds could fail to link the
   blobs. Forward slashes are now used for the paths, and the underscore
   is only added for 32-bit x86.

-  **Scons:** Fix, in the ``linker`` resource mode, blob paths were
   turned into linker symbol names, so modules whose names differed only
   in characters that map to ``_``, e.g. ``a.b`` and ``a_b``, could
   collide. Blob symbol bases are now restricted to ASCII letters,
   digits, and underscores, adding a hash of the source filename where
   needed to make them unique, and their readable part is limited to
   keep blob filenames within Windows path limits. The ``#embed`` path
   is relative to the generated file rather than the working directory.

-  **Scons:** Fix, interrupting a build left compiler processes running
   and spawn threads blocked on their output pipes, and hanging child
   processes could block indefinitely. Interrupts now stop the spawn
   threads and kill the compiler process family, with process tree
   termination on Windows, and process communication and import
   detection have timeouts.

-  **Scons:** Fix, external C caching tools such as ``ccache`` could
   reuse a compiled object when the contents of an embedded constant
   blob changed, since the generated C code itself did not change. The
   generated code for the ``c23_embed`` and ``incbin`` resource modes
   now includes a checksum of the blob, so caches notice the change.

-  **Scons:** Fix, unexpected Python exceptions in Scons build actions
   were converted to build errors without their traceback, so only the
   message was shown. The traceback is now passed through.

-  **Scons:** Fix, clcache accepted cache entries with missing or
   zero-sized object files, which caused linker errors, and only checked
   that the object file existed after compilation. Unusable entries are
   now removed and treated as misses, and only successful compilations
   with a usable object file are cached.

-  **Scons:** Fix, compiler command lines in ``CC`` and ``CXX`` were
   treated as a single path, so options were lost and unquoted Windows
   paths with spaces failed. The command line is now split into compiler
   path and options, options are preserved when injecting ``ccache``,
   and compiler detection uses the split path.

-  **Scons:** Fix, Scons imported ``readline`` for its interactive mode,
   which could pull in ``libedit`` and emit termcap warnings. The import
   is now blocked for the non-interactive build.

-  **Scons:** Fix, on Python 2, Scons arguments were not decoded with
   the ``argument_encoding`` option it expects, and a missing
   ``sys.__stdout__.encoding`` could fail decoding. Arguments are
   decoded only on Python 2 with the expected option, and missing
   encodings fall back to locale and UTF-8. Environment variable updates
   now tolerate missing entries and encode Python 2 unicode values for
   subprocess compatibility.

-  **Scons:** Fix, adapted Python header include paths were appended
   behind the normal include paths, so they were not reliably preferred.
   The adapted directory is now prepended, and the duplicate
   ``SYSFLAG_DONTWRITEBYTECODE`` build definition was removed.

-  **Scons:** Fix, Homebrew ccache guesses pointed at a directory
   instead of the binary and accepted directories as binaries, and the
   ``CLCACHE_MEMCACHED`` warning was emitted during ccache setup. The
   guesses point at ``ccache`` binaries, only files are accepted, and
   the warning moved into clcache setup.

-  **Scons:** Fix, Scons options, environment variables, build
   definitions, no-deployment flags, plugin preprocessor symbols,
   include directories, and link inputs were emitted in nondeterministic
   order. They are now sorted, and plugin APIs are asserted not to
   return sets.

-  **UI:** Fix, conflicting data file destination paths were only
   detected for exact path matches, so non-normalized paths could fail
   later at run time. Conflicts now use normalized paths and
   case-insensitive comparison on such file systems, with an error that
   names the reason.

-  **UI:** Fix, ``--version`` required a usable C compiler and could
   give an error message or attempt downloads. It now uses a download
   mode of ``no`` and reports ``Version C compiler: not found.``
   instead, and the separate ``assume_yes_for_downloads`` and
   ``download_ok`` flags were merged into one download mode of ``no``,
   ``ask``, or ``yes``.

-  **UI:** Fix, the error message for a debugger that was not found in
   ``PATH`` was missing the debugger name, and the module parameter
   error had a stray quote. Both messages are now formatted correctly.

-  **UI:** Fix, path checks used manual decisions and did not reject
   paths that were only a drive or a root without a drive. Path validity
   decisions now carry a reason and are used for legal path errors and
   DLL directory scans.

-  **UI:** Fix, user input paths from command-line options and
   environment variables were not normalized consistently, and ``~``
   expansion on Windows could treat ``~1.txt`` as a user home. Paths are
   now normalized at the option boundaries, including data files, icons,
   installer outputs, container paths, and external tools, and Windows
   only expands the plain ``~`` shorthand.

-  **UI:** Fix, the unusual-code warning for a local module shadowing a
   standard library module used a nonexistent attribute and could crash.
   It now uses the actual module filename found during import.

-  **UI:** Fix, flushing the standard output streams could abort with
   ``BrokenPipeError`` when the output was piped, e.g. into ``head``, or
   with ``EINVAL`` for a detached Windows console, and the line-buffered
   redirector writes and flushes had the same problem. These errors are
   now ignored, while other errors still propagate.

-  **Reports:** Sensitive option values are now redacted in compilation
   reports and container command output by matching option name
   patterns, including abbreviated long options, with default patterns
   for ``password``, ``salt``, and ``secret`` options.

-  **PGO:** Fix, demoting unused modules to bytecode crashed when a
   plugin provided fake modules for them, since only trigger modules
   were replaced in the plugin module tables. Fake modules are now
   replaced as well, and only actual compiled modules get source code
   assigned.

-  **PGO:** Fix, cached modules demoted to bytecode were compiled
   without the module facts needed for plugin decisions, so docstring
   removal and the package flag passed to the frozen module bytecode
   hook could be wrong. The module name, package status, and docstring
   decision are now passed explicitly, with docstring decisions
   available by module name and filename for modules not in the registry
   yet.

-  **PGO:** Fix, modules that were too complex to compile and demoted to
   bytecode used a separate path without plugin docstring decisions.
   They now use the shared demotion path, so docstring decisions are
   applied consistently.

-  **Persistence:** Fix, code object positional-only argument names were
   serialized as a tuple, parameter details were restored with the wrong
   types, and ``co_qualname``, future flags, and async generator
   expressions were missing when saved code objects were loaded. The
   details are now serialized and restored correctly. Temporary variable
   types, variable versions, and persisted version numbers for
   assignment and deletion nodes are now restored as well.

-  **Project:** Fix, unknown ``[tool.uv]`` config keys always produced a
   warning, including known keys that do not affect how the project is
   built. The known ``index``, ``managed``, and ``sources`` keys are now
   ignored, and the warning for unknown keys was reworded.

-  **Distributions:** Fix, distribution metadata handling now tolerates
   missing metadata and falls back to the ``.dist-info`` directory name
   for Debian packages, only logs a missing distribution warning when
   the lookup was unsuccessful, and detects the vendored
   ``setuptools/_vendor`` path.

-  **Multidist:** Fix, multidist basename detection stripped any
   trailing characters matching ``.py``/``.exe``/``.bin`` instead of
   actual extensions, did not normalize case for matching, and inserted
   module names and basenames without quoting. It now strips only real
   extensions, compares normalized names, and uses ``repr`` for
   generated code.

-  **Distutils:** Fix, the check that rejects ``--project`` together
   with ``--main`` did not recognize ``--module`` and ``--mode=package``
   as module mode, so the combination could pass. Both forms are now
   treated as module mode.

-  **Quality:** Fix, the stderr filter for tool calls treated the
   presence of unfiltered error lines as a successful filtered run, so a
   failing tool could be reported as success, while output that was
   entirely benign kept the failure. It now returns success only when
   there was output and all of it was filtered as benign, and leaves the
   exit code in effect otherwise.

-  **Watch:** Fix, the watch tool did not recompile a case when the
   selected Python installation version changed, since the compilation
   report's Python version was not considered. The Python version is now
   read from the report and compared with the selected interpreter, and
   existing Pipenv virtualenvs are checked and recreated when their
   Python version differs.

-  **NoGIL:** Fix, GCC warned about ``stringop-overflow`` in the NULL
   branch it creates for atomic reference count operations in
   free-threaded CPython code, which is GCC bug 105585. The warning is
   now disabled for GCC builds of such code, unless warnings are errors.

-  **NoGIL:** Fix, Scons is not free-threading safe and gave sporadic
   errors during parallel builds with free-threaded Python.
   ``PYTHON_GIL=1`` is now set for the build tool only.

-  **NoGIL:** Fix, string reuse and in-place operations used
   ``Py_REFCNT(...) == 1``, which is not sufficient for free-threaded
   builds and could mutate shared objects. They now use
   ``_PyObject_IsUniquelyReferenced`` with a fallback for Python before
   3.13.4.

-  **NoGIL:** Fix, module and builtin dictionary lookups returned
   borrowed references in free-threaded builds, while concurrent
   mutation could invalidate them, and builtin caches were updated
   without atomics. The lookups now return owned references using
   critical sections, builtin caches use atomic operations, and unlocked
   static caches are avoided.

-  **MSYS2:** Fix, the runner created for entry points used a
   non-normalized path, which could produce mixed path separators. The
   generated runner filename now uses ``getNormalizedPathJoin``.

-  **MSYS2:** Fix, MSYS2 package detection checked for Anaconda Python
   instead of MSYS2 and POSIX Windows Python, so MSYS2 packages were not
   detected there. The check now uses the MSYS2 flavors.

Package Support
===============

-  **Standalone:** Added the missing ``._uuid`` dependency for the
   ``psycopg_c._psycopg`` extension module, like it already existed for
   ``psycopg_binary._psycopg``, so its dynamically imported UUID module
   is included. (Added in 4.3.2 already.)

-  **Standalone:** Added ``pyodbc`` to the modules that package system
   DLLs on macOS, so the dynamic library dependencies of its extension
   module are included. (Added in 4.3.4 already.)

-  **Standalone:** Added missing implicit imports for
   ``urllib3.contrib.resolver.factories`` and
   ``urllib3.contrib.resolver._async.factories``, so the resolver
   implementations that these factories load dynamically are included in
   standalone builds. (Added in 4.3.4 already.)

-  **Standalone:** Added support for the ``vLLM`` package, including
   data files for ``flashinfer``, ``cuda.tile``, and the ``templates``
   directories of ``torch._inductor.kernel`` and its ``flex`` variant,
   plus the ``tvm_ffi`` include directory and ``libtvm_ffi`` DLLs.

-  **Standalone:** Extended ``vLLM`` and added ``SGLang`` support,
   including the CUDA, NCCL, and NVSHMEM binding layers, ``cutlass``,
   and kernel packages such as ``flash_attn``, ``flashinfer``,
   ``sgl_kernel``, ``triton_kernels``, ``deep_ep``, ``deep_gemm``,
   ``quack``, ``xgrammar``, and ``kernels``, with their metadata, data
   files, CUDA and Triton kernel sources, and ``*.jinja`` chat
   templates.

-  **Standalone:** Added support for the ``triton`` package, including
   implicit imports for its backends, data files for the AMD and NVIDIA
   backends and their ``driver.c``, Python headers for in-place C
   compilation, and a replacement for ``triton_key`` with the value of
   the build environment. The ``cuda_utils`` module is not covered yet.

-  **Standalone:** Avoided including the Qt plugins and fonts of
   non-headless ``opencv-python`` when a Qt binding plugin is enabled,
   since they conflict with the binding's own Qt libraries, and added a
   warning recommending ``opencv-python-headless`` instead.

-  **Standalone:** Added support for newer ``astropy`` versions. PLY
   parser construction methods now request frame locals through the new
   ``frame_locals`` configuration, generated lexer and parser tables are
   included as implicit imports and no longer written into the compiled
   program's directory, IERS data files are included, and the constants
   data modules use wildcard imports.

-  **Plugins:** Added a ``numba`` plugin. It compiles the modules of the
   ``numba`` package to bytecode, since Numba JITs functions of its own
   package even when the JIT is disabled, and leaves functions using the
   common Numba JIT decorators uncompiled when the JIT is enabled, plus
   ``stencil`` decorated functions always. The on-disk cache is disabled
   in standalone mode, where compiled functions have no file backing.
   The new ``--numba-enable-jit`` option controls the JIT, defaulting to
   ``no`` in standalone mode and ``yes`` otherwise.

-  **Standalone:** Added the missing implicit import for
   ``pydantic.type_adapter``.

-  **Standalone:** Added CUDA 13 and NVVM library paths for ``nvidia``,
   the runtime version library for ``cutlass``, package configuration
   for ``humming``, and data files for ``flashinfer``, ``sglang``,
   ``torch``, and ``vllm``.

-  **Standalone:** Platform backends of ``pywebview`` are now included
   by default and only backends unusable on the current platform are
   excluded, so new backends work without a Nuitka change. Added the
   .NET 4.6.2 webview DLLs and updated the EdgeChromium native path
   workaround.

-  **macOS:** Added PyQt6 support, including Qt library and translation
   target paths, framework detection, WebEngine process paths, and
   framework bundle normalization with Mach-O checks, helper executable
   rpaths, and version symlinks. Removed the PyQt6 unsupported check and
   filtered non-DLL Qt plugin files from wheels.

-  **Standalone:** Fixed the ``vLLM`` lazy-loader mapping to track
   submodule attributes by submodule name with the attribute names as
   values, so lazy-loaded attributes are included correctly.

-  **Standalone:** Added the ``torchvision.extension._C_stable``
   implicit dependency, since it is a DLL named like an extension
   module.

-  **Standalone:** Removed the unnecessary ``pyarrow._*`` implicit
   imports for ``dask.dataframe``, keeping only the substrait and
   parquet encryption submodules of ``pyarrow``, which are imported
   dynamically.

-  **Standalone:** The ``accessible_output2`` package configuration now
   includes the DLLs of its ``lib`` directory for Windows only, instead
   of including the directory as data files on all platforms, since that
   directory only contains Windows screen reader DLLs.

-  **Standalone:** Added lazy loader support for ``filelock``, covering
   its lazy attributes, the ``_EXPORTS`` mapping of ``filelock._soft``,
   and the async exports in ``filelock._soft._read_write`` and
   ``filelock._sqlite``. ``filelock.asyncio`` is now followed for
   ``filelock`` 3.15 and later.

New Features
============

-  **Python 3.15:** Pronounced Python 3.15 as officially supported. The
   recommended working version and the recommendation for commercial
   usage remain Python 3.13 until the bloat from deferred annotations is
   under better control.

-  **Python 3.16:** Added experimental support for Python 3.16, which is
   now partially supported. Initialization and opcode handling are
   covered, the ``site`` and ``verbose`` flags use the new configuration
   API, the new ``_Py_LATIN1_CHR`` dangerous macro is handled, and
   ``python3.16`` shebangs are recognized. With 3.16a2 on Linux, most
   things work.

-  **Python 3.14+:** Annotation source generation now handles shadowed
   builtins through ``builtins``, f-strings, lambdas with full parameter
   signatures (positional-only markers, defaults, keyword-only
   arguments, ``*args``, and ``**kwargs``), builtin and hard-import
   calls, unpacking, method operations, runtime paths, module
   attributes, class scopes, and raise branches. This allows more
   ``__annotate__`` functions to be generated from source instead of
   falling back to bytecode.

-  **Python 3.15+:** Added support for module export hooks, where an
   extension module provides a ``PyModExport_<name>`` or
   ``PyModExportU_<name>`` function returning a slots array, which
   CPython prefers over the ``PyInit_<name>`` entry point function, with
   the meta path based loader checking for it first and falling back to
   ``PyInit_``. Modules from export hooks are created with
   ``PyModule_FromSlotsAndSpec``, with a ``SystemError`` reported for
   hooks that fail without setting an exception or raise an unreported
   one, and a missing export function now gives an ``ImportError``
   naming both functions that were tried. (Added in 4.3.1 already.)

-  **OpenBSD:** Added onefile mode support, removing OpenBSD from the
   list of systems where only standalone mode was supported. (Added in
   4.3.2 already.)

-  **Python 3.14:** Remote debugging via PEP 768 is now disabled in
   compiled programs, so another process cannot attach through
   ``sys.remote_exec`` and execute code in them. The new
   ``--devel-remote-debug`` option keeps the interface enabled for
   development. (Added in 4.3.5 already.)

-  **Python 3.12.5+:** The Python build script now builds Tcl/Tk 9 from
   source with ``--enable-zipfs``, so Tkinter can use the DLL overlay
   path and standalone distributions no longer need the many separate
   Tcl/Tk data files. Downloads are shared between Python and Tcl/Tk,
   and installation works for non-writable prefixes. The appended zip
   overlay is preserved when binaries are stripped or their RPATHs are
   changed.

-  **Plugins:** Added the ``onFinalResultFinished`` hook, which runs
   after all ``onFinalResult`` modifications, so plugins can inspect the
   final binary, e.g. to calculate its checksum. (Added in 4.3.5
   already.)

-  **Onefile:** Added an ``overlay`` resource mode, which attaches the
   onefile payload to the end of the executable instead of embedding it
   as a constant blob. It is used automatically on Windows when the
   payload would exceed the PE file size limit. The bootstrap maps its
   own executable, uses the certificate table when the file is signed to
   find the payload end, and unpacks from there. Currently only Windows
   onefile mode supports this, as other OSes don't encounter these
   limits.

-  **Onefile:** Enhanced payload caching. The payload now starts with a
   table of contents containing checksums, sizes, and symlink and
   executable flags, so unpacked files can be validated without
   decompressing the payload. The CRC32 is encoded in the file
   modification time, and the deprecated ``--onefile-as-archive`` option
   is now a no-op and hidden, with the separate compression cache and
   its ``--disable-cache=compression`` name removed.

-  **Plugins:** The ``source-inclusion`` plugin now supports module
   mode. Since there is no unique main program,
   ``--source-inclusion-main`` names a program that exercises the
   compiled module, and the recorded source hook is installed before the
   top-level module body. The ``dash`` package configuration now warns
   when ``dash.long_callback`` uses ``inspect.getsource()`` for caching
   and recommends the plugin and option.

-  **Plugins:** The ``tk-inter`` plugin now detects Tcl/Tk libraries
   embedded in DLL zip overlays, avoids packaging duplicate data
   directories when they are used, and sets or clears ``TCL_LIBRARY``
   and ``TK_LIBRARY`` according to where the libraries were found. Tk
   version detection on Python 2 now uses the correct module name.

-  **macOS:** Added support for C backtraces with
   ``--experimental=dump-c-tracebacks``, including Mach-O symbol lookup
   and signal-context unwinding on x86_64, i386, and ARM64.

-  **UI:** Added a ``barflow`` progress bar backend, selectable with
   ``--progress-bar=barflow``. It is not selected by ``auto``, which
   still prefers ``tqdm`` and then ``rich``.

-  **Targets:** Added the experimental ``nuitka.targets`` package with
   ABI specifications for the native platform, ``wasm32-wasi``, and
   ``i686-w64-mingw32``, carrying C ``long`` and ``long long`` sizes,
   pointer size, binary format, RPATH usage, and Python digit limits.
   ``--target`` now defaults to ``native`` and accepts aliases such as
   ``wasi``, ``wasm32-wasip1``, ``win32``, and ``windows-x86``, and
   unknown targets are rejected. Code generation takes C type limits
   from the selected target instead of the running Python.

-  **WASI:** Added experimental cross compilation and runtime support
   for ``--target=wasm32-wasi``. It uses Clang mode with WASI SDK 20,
   downloaded and cached unless ``--wasi-sdk-path`` is given, and a WASI
   CPython prefix, downloaded and cached unless ``--wasi-python-prefix``
   is given. Binaries get the ``.wasm`` extension and are run through
   Wasmtime 50, with DLL detection and extension module loading skipped
   for the target.

-  **Win32:** Added the experimental ``i686-w64-mingw32`` cross target.
   ``--win32-python-exe`` starts the 32-bit Windows Python as a broker
   to query its prefix, include path, DLL, and static library,
   translating paths with ``wslpath``, ``winepath``, or relative to the
   executable. Produced binaries are run directly on Windows and WSL,
   and through Wine on other hosts. Non-Windows hosts require ``--zig``.

-  **Targets:** Compile-time evaluation now runs in the target Python
   through a framed JSON broker. Hard import constants,
   ``sys.version_info`` values, and ``importlib`` package discovery use
   the target, so version-dependent constants and module availability
   follow the target rather than the host. Targets without DLL support,
   such as WASI, skip DLL detection entirely.

-  **NoGIL:** Added experimental support for compiling and running with
   free-threaded Python builds. Compiled types use per-free-list locks,
   list operations use critical sections, dictionary helpers have
   borrowed and new-reference variants for free-threaded builds, frame
   caches are thread safe, and pending calls are processed at thread
   checkpoints. Testing is ongoing, with Python 3.13t best covered so
   far.

-  **UI:** The recommended Python version for commercial usage was
   bumped to 3.13.

-  **Debugging:** Added ``--debug-thread-sanitizer`` for GCC and Clang
   on Linux and macOS, passing ``-fsanitize=thread`` to the compiler and
   linker and keeping debug information. It cannot be combined with
   ``--debug-address-sanitizer`` and is not available on Windows. For
   compiled extension modules, the host program must preload the
   ThreadSanitizer runtime, e.g. via ``LD_PRELOAD`` on Linux or
   ``DYLD_INSERT_LIBRARIES`` on macOS.

-  **Plugins:** Added a ``frame_locals`` anti-bloat configuration item
   and ``decideNeedsFrameLocalsProxy`` plugin hook, which decide per
   function or class whether a frame locals proxy is needed, using
   qualified name patterns. The locals struct is still only published in
   the frame when required, keeping the normal case faster and more
   compact. Added a ``QualifiedName`` base class so function and class
   qualified names can be matched like module names.

-  **Plugins:** Added a non-deployment handler for ``pickle`` that turns
   an ``ImportError`` raised while loading pickle data into a
   ``RuntimeError`` naming the missing module and recommending
   ``--include-module`` for it. The standard library package
   configuration was also split into shared, Python2-only, and
   Python3-only files, so Python3 compilations no longer load the
   Python2-only parts.

-  **Python 3.15+:** Added support for the ``sentinel`` built-in,
   including the correct ``__module__`` value for sentinels created in
   compiled code, type shape and attribute knowledge, and PGO type
   checks.

-  **Module:** Added ``--module-force-namespace``, which requires a
   compiled module to be loaded below the given namespace, with an empty
   namespace requiring top-level loading. This makes ``__name__`` and
   ``__package__`` compile time constants and allows more optimization
   in module mode.

-  **Container:** Added ``--container-python-version`` to build and use
   a different Python inside the container, plus
   ``--container-requirements`` and ``--container-wheels-dir`` to
   install packages before compiling. Project requirements and options
   are now checked against the container environment, with project
   parsing deferred to the in-container Nuitka. A CentOS Stream 8
   container definition is also included.

-  **Plugins:** Added ``--gi-version`` to select the version of a
   GObject Introspection namespace when multiple versions are installed.
   Versions are propagated from parent namespaces and dependencies, and
   used for typelib data files, dependencies, and platform specific
   namespace imports.

-  **UI:** ``--lto=auto`` now detects ``-flto`` and ``-fno-lto`` flags
   in ``CFLAGS``, ``CCFLAGS``, ``CXXFLAGS``, and ``LDFLAGS``, and
   resolves accordingly. Conflicting flags in the environment, or
   conflicts with an explicit ``--lto=yes`` or ``--lto=no``, are now
   errors.

-  **UI:** Added the ``no_unraisable`` Python flag, which compiles out
   Nuitka's own unraisable exception writes on all versions and ignores
   CPython internal unraisable writes on Python 3.8 and later.

-  **PGO:** Added standalone and app-dist profiling support. The
   distribution is prepared before the profiling run and reset before
   the final compilation pass, and MSVC PGD/PGC files are kept in the
   build directory.

-  **Plugins:** Added a ``plugin_priority`` attribute to request that a
   plugin is called later, e.g. for signing after compression. Active
   plugins are sorted stably by it, keeping the standard and user plugin
   order for equal priorities.

-  **Plugins:** Added a ``downloads`` section to the Nuitka Package
   Configuration, which downloads files into the Nuitka cache for
   inclusion, and added the ``tiktoken`` data file download and cache
   environment setup.

-  **Plugins:** Added CuTe DSL support to the ``numba`` plugin, keeping
   functions decorated with ``cutlass.cute.jit`` and
   ``cutlass.cute.kernel`` uncompiled since the CuTe DSL rewrites their
   ``__code__``. Decorator matching now uses fully qualified names
   resolved through import statements, so aliases like ``from numba
   import jit`` are recognized, and Numba nested functions now work too.
   The JIT disable reason now distinguishes an explicit
   ``--numba-enable-jit=no`` from the standalone default.

-  **Plugins:** Replaced the uncompiled decorator name hook with JIT
   decorator registrations that can request bytecode or run a callback
   with the decorated function's source range. Added ``AstUnparsing``
   for Python versions without ``ast.unparse``, preserved source line
   numbers for bytecode functions, and registered Triton, CuTe, and CUDA
   tile decorators for source inclusion.

-  **Plugins:** Added support for plugins that replaced other plugins to
   recognize the name they were enabled with, before renames are
   applied, through ``getPluginsEnabledUnrenamed``.

-  **Distutils:** Project requirement checks now work without
   ``packaging`` or ``pip``, by parsing PEP 508 requirements and PEP 440
   versions with a fallback implementation, e.g. in a ``uv`` virtualenv.
   Unmet requirements are reported as unsatisfied rather than
   uninstalled.

-  **Plugins:** Added experimental ``cutlass.cute.experimental.jit`` and
   ``cutlass.cute.experimental.kernel`` and
   ``triton.experimental.gluon.jit`` decorators, handled like their
   stable counterparts for bytecode and source inclusion.

-  **Debugging:** Added ``--devel-show-slow-paths``, which reports
   runtime slow paths taken by generators, coroutines, and async
   generators to stderr. The previous disabled trace blocks were
   replaced with tracing macros.

-  **UI:** Command line help now uses descriptive metavars for module
   patterns, paths, choices, packages, directories, and plugin options,
   and no longer shows metavars for boolean flags. Always-enabled
   package-support plugin options are also shown in the default help.

-  **macOS:** PySide6 applications in app-bundle mode now load the
   bundle icon into ``QApplication``, using the icon filename for the
   plist. A standalone macOS test covers the icon.

Optimization
============

-  Type descriptions are now exported uniformly as pointer variables and
   declared only in the generated module that uses them, so adding a
   description no longer changes the shared ``__constants.h`` header and
   thereby avoids rebuilding unrelated modules. (Added in 4.3.1
   already.)

-  **Scons:** Fix, the LTO job count was part of the C compilation
   flags, so the number of CPUs became part of the ``ccache`` key and
   made caching less successful. C compilation now uses plain ``-flto``,
   while the job count remains in the linker flags where parallel LTO
   matters. (Fixed in 4.3.5 already.)

-  **Scons:** Constant blob symbols are now marked with hidden
   visibility on ELF, since they are only referenced directly and were
   otherwise exported with ``-export-dynamic`` for no reason. (Added in
   4.3.5 already.)

-  **Scons:** Include paths below the Nuitka and Python installations
   are now replaced with build directory local symbolic links of stable
   names, and paths outside these roots get stable derived names. This
   keeps compiler command lines identical across machines, allowing
   ``ccache`` results to be shared and builds to be more reproducible.

-  **Imports:** Compiled modules and startup modules such as the main
   module, ``__parents_main__``, multiprocessing, joblib, and anyio
   helpers now load through their loader entries directly.
   ``ModuleSpec`` values carry a loader instance, module directory and
   file values use the runtime module name when available, and repeated
   ``findEntry`` lookups and extra C-API calls during startup are
   avoided.

-  **Variables:** Value traces now detect more local variables as
   definitely initialized, and unused variables are removed from local
   dict mappings, e.g. ``__class__`` after its ``super`` usage
   disappears, reducing unbound-local error handling and locals dict
   overhead.

-  **Code Generation:** The cleanup exception handler is now an
   always-false conditional block rather than a ``goto`` and label,
   removing an unnecessary jump from the normal path of generated code.

-  **Code Generation:** Cleanup code for newly created locals
   dictionaries now uses the scoped ``withCleanupFinally`` helper, so
   the dictionary is released by the local exception handler instead of
   being kept in the outer cleanup scope, and the created dictionary
   variable is used consistently when the dictionary already exists.

-  **Subscripts:** Constant subscripts of tuples and tuple subclasses,
   e.g. named tuples, now use a direct table access fast path, with
   ``IndexError`` messages matching tuples.

-  **Hard Imports:** Added hard import nodes for ``os.path.join``,
   ``importlib.resources.open_binary`` and ``open_text``, their
   ``importlib_resources`` backport variants, and runtime-relative
   paths, plus a vectorcall-based ``CALL_FUNCTION_WITH_ARGS`` helper
   used by ``print`` and ``zip``. The generated resource calls use the
   module of the recognized call, so the backport variants import from
   ``importlib_resources``.

-  **Optimization:** More C-API calls were replaced with Nuitka helpers,
   including ``CHECK_AND_CLEAR_ATTRIBUTE_ERROR_OCCURRED`` and
   ``CHECK_AND_CLEAR_TYPE_ERROR_OCCURRED``, reducing temporary exception
   handling in generated code.

-  **Optimization:** All direct CPython dictionary access in
   Nuitka-owned code now goes through the ``DICT_`` helpers implemented
   directly on the ``PyDictObject`` state, so dictionaries can still be
   freely passed between Nuitka and CPython. Added
   ``DICT_SET_ITEM_STRING``, ``DICT_REMOVE_ITEM_STRING``,
   ``DICT_GET_ITEM_STRING``, ``DICT_UPDATE_FROM``, and
   ``DICT_UPDATE_FROM_SEQ``, replacing ``PyDict_SetItem``,
   ``PyDict_DelItem``, ``PyDict_GetItemString``, ``PyDict_Merge``,
   ``PyDict_MergeFromSeq2``, and ``PyDict_Update`` in the loader,
   exception state handling, built-ins, attributes, keyword arguments,
   frame locals, and deepcopy.

-  **Optimization:** Added dictionary set implementations without Python
   C-API calls for all supported versions, generated from a template and
   using dedicated lookup functions instead of the CPython lookup
   function pointers. Added ``DICT_SET_ITEM1``, which consumes the value
   reference on success and failure.

-  **Optimization:** Used ``CHECK_IF_TRUE`` for truth checks and
   ``RICH_COMPARE_*_NBOOL_*`` for comparisons, compared with ``Py_None``
   directly since ``Py_IsNone`` is not available on all supported Python
   versions, and used ``Nuitka_PyLong_AsLongAndOverflow`` in
   ``sys._getframemodulename``, avoiding calls into the Python C-API
   implementation.

-  **Optimization:** Fetched exception checks now carry the unlikely
   branch hint, so the C compiler does not treat error exits with the
   same weight as the normal path.

-  **Python 3.10+:** Added a dedicated ``NameError`` creation node, so
   manually created exceptions support the keyword-only ``name``
   argument and carry the ``name`` attribute.

-  **Optimization:** Type lookups on Python 3.11 to 3.15 now read
   CPython's per-interpreter lookup cache directly, avoiding a call into
   the Python DLL on Windows, while free-threaded builds and Python 3.16
   keep using ``_PyType_Lookup``. This reduces ``with`` statement
   overhead by about 15%, since its ``__enter__`` and ``__exit__``
   lookups commonly hit the cache.

-  **Optimization:** Added ``Nuitka_PyLong_AsSsize_t``,
   ``Nuitka_PyLong_AsSsize_tAndOverflow``, and
   ``Nuitka_Number_AsSsize_t``, replacing the Python C-API equivalents
   in slicing, subscripting, list indexing, and ``int`` construction,
   with the version-specific overflow and type error messages preserved.

-  **Strings:** Added specialized operation nodes for the ``casefold``,
   ``isascii``, ``isdecimal``, ``isidentifier``, ``isnumeric``, and
   ``isprintable`` methods of ``str``, so calls to them compile to
   direct helpers instead of generic method calls.

-  **Variables:** Added ``getUnboundLocalErrorMessage``, which uses the
   short message unless full compat mode is enabled, avoiding the
   code-object based message construction. Frame-less outline code such
   as comprehensions now generates ``Nuitka_FormatUnboundLocalError``
   instead of asserting that a frame based error is available.

-  **Variables:** Module variable reads now use specialized checked,
   checked-global, and infallible accessors, with the error handling
   moved into the accessor. This reduces branches and temporaries, and
   lets the C compiler inline an accessor that is used once without
   forcing inline code at every use.

-  **Variables:** Added an infallible module variable accessor variant
   for the experimental ``no-module-globals-deleted`` mode. Escaped
   module variables that are still known to be assigned are tracked in
   value traces, so reads after an escape can use the infallible
   accessor, and non-deployment builds check for an unexpectedly deleted
   global and exit with an error instead of returning ``NULL``.

-  **Trace Collections:** Trace collection merging now copies the first
   collection's dictionary and uses lists instead of sets for the
   normally small version collections, avoiding generator and set
   objects and speeding up compilation by about 5%.

-  **Trace Collections:** Merge trace flattening and deduplication moved
   to the collection layer and only happens when a nested merge is
   present, with a direct two-trace merge path. The loop dependency and
   cached must-have-value state of merge traces are now a single state
   field, and single-predecessor behavior moved into a mixin, reducing
   per-merge memory use and speeding up decisions.

-  **Trace Collections:** The value trace implementation moved to
   ``nuitka.optimizations.value_traces``, with generated
   ``ValueTraceMerge2`` through ``ValueTraceMerge6`` classes that use
   direct trace slots and unrolled hot methods. Nested merges are
   flattened through dedicated helpers, and two-trace merges are
   special-cased, saving memory and avoiding loops for the common merge
   sizes.

-  **Frame Caching:** Compiled frame caches now use a
   ``Nuitka_FrameCacheHandle`` with an in-use flag, falling back to an
   uncached frame when another call owns the cache. Idle cached frames
   drop their hidden locals and are untracked by the garbage collector,
   and ownership is tracked for normal returns, exception exits, and
   generator frames.

-  **Scons:** Scons builds now use a generated
   ``source_files_index.txt`` created after generated sources are
   complete, instead of scanning source directories, so the backend,
   offsets, and onefile builds use the precise list of generated files
   and avoid directory scans.

-  **Trace Collections:** ``mustHaveValue`` queries now pass a per-query
   context that caches loop dependent merge results, so shared trace
   subgraphs are not revisited exponentially. Results that depended on a
   loop recursion assumption are discarded when the assumption no longer
   applies.

-  **Trace Collections:** ``isUnchangedResumeTrace`` queries now cache
   their answers per query, so shared merge traces are not traversed
   repeatedly. The trace graph does not change during a query, so the
   cached answers stay valid.

-  **Dictionaries:** Dictionary mutation helpers now pass the thread
   state through, so watcher callbacks and free-threaded operations can
   use it. Added hash and equality supplied lookups for cache
   dictionaries and free-threaded set and delete implementations, and
   preserved watcher bits in version tags.

-  **Dictionaries:** Added ``MAKE_DICT_FROM_KWARGS`` and used it in the
   generated call helpers, replacing the repeated private
   ``_PyDict_NewPresized`` and set loop for keyword arguments.

-  **Dictionaries:** Added ``MAKE_DICT_PRESIZED`` and a unicode-only
   variant, so dictionaries with constant string keys use a compact keys
   object, and used the unicode variants at C call sites with known
   string keys. The keyword argument dictionary is pre-sized and uses
   the unicode-only keys object.

-  **Dictionaries:** Added untracked set variants that skip garbage
   collection tracking and watcher notifications for Nuitka-owned
   dictionaries, and used them for dictionary creations and constant
   caches, also using value reference ownership transfer.

-  **Dictionaries:** Added constant blob tags for empty dictionaries and
   for dictionaries and frozendicts with unicode-only keys, and the blob
   decoder now uses the pre-sized dictionary helpers.

-  **Dictionaries:** Dictionary and frozendict copies now use the
   pre-sized dictionary helpers, with the unicode-only keys variant when
   possible.

-  **Dictionaries:** Added infallible variants of the dictionary item
   insertion helpers for keys known to be hashable, and used them during
   dictionary creation to skip result checks and error exits. This
   generates more compact code with less local churn for the C compiler,
   reducing the generated C code size for large dictionaries.

-  **Dictionaries:** Extended the infallible dictionary item insertion
   helpers to dictionary copying, locals, module registration, deep
   copy, and frame locals. ``Nuitka_SetModule`` and
   ``Nuitka_SetModuleString`` now return void. Generated dictionary
   update and set code, and locals assignment for known dictionary
   shapes, use the infallible variants too, adding checks to previously
   unchecked locations.

-  **Optimization:** Tuple and dictionary untracking is now implemented
   locally instead of using private CPython garbage collection API
   calls, making garbage collection of containers faster.

-  **Optimization:** Added ``LIST_DEL_SLICE`` for exact list slice
   deletion, with the same index clamping as ``PyList_SetSlice`` and
   deferred reference releases, and used it for ``sys.path`` and joblib
   argument cleanup in the main program.

-  **Imports:** Added dedicated nodes for ``sys.modules`` lookups,
   ``get``, ``pop``, assignment, and deletion, using the loader entry as
   the source of truth for included modules. ``importlib.reload`` is
   supported for private modules, which are kept out of ``sys.modules``
   and marked in the compilation report.

-  **Standalone:** Copied ELF and Mach-O shared libraries and extension
   modules are now stripped of symbols unless ``--unstripped`` or a
   debug or runtime trace mode requires them, reducing the size of
   standalone distributions. Known ``strip`` failures leave the file
   unstripped, and ELF files whose load segments would no longer be
   aligned after stripping are restored to the unstripped copy.

-  **Optimization:** Specialized attribute calls now compute the
   replacement expression immediately with ``computedExpressionResult``,
   unused ``str is bytes`` branches were removed, and a bug that
   reported too many generated base mixin aliases due to incorrect name
   matching was corrected.

-  **Optimization:** Added a dedicated ``delattr`` node and specialized
   ``getattr``, ``setattr``, ``delattr``, and ``hasattr`` with constant
   attribute names. CPython 3.11+ error message details for non-string
   attribute names are reported, constant-name ``setattr``/``delattr``
   calls are reduced to attribute statements when the result is unused,
   and compile-time constant type helpers were added.

-  **Optimization:** Exact type shapes are now marked hashable, and the
   default ``hasShapeTypeExact`` predicate was added, so type objects
   can use the hashable fast paths.

-  **Windows:** The onefile splash screen is now implemented in C
   instead of C++, so onefile builds no longer require a C++ compiler
   for it, and the unused ``Shlwapi`` library was dropped from the link
   libraries.

-  **Python 3.11+:** Attribute lookups and method calls on instances
   with managed dictionaries now read CPython's inline values and cached
   keys directly, avoiding creation of an instance dictionary. Attribute
   errors also get the ``name`` and ``obj`` details attached, matching
   CPython.

-  **Optimization:** Thread state lookup on Python 3.12+ now reads the
   runtime or thread-local storage directly where safe, avoiding a C-API
   call for every ``PyThreadState_GET``.

-  **Optimization:** Loop lookup now continues through outline functions
   instead of stopping there, while still stopping at real function
   bodies, so loops are no longer missed at outline boundaries.

-  **Optimization:** Node classes now reject redeclared ``__slots__``
   and ``named_children``, and dead slots were removed, reducing memory
   use and preventing inconsistencies.

-  **Optimization:** Module trees are now frozen before code generation,
   and the GC thresholds are raised for large compilations, so
   per-module objects are collected before repeated full collections.
   This gives large speedups for compilations past 20K modules and
   modest gains for intermediate ones.

-  **Optimization:** Recursive exception normalization now uses the
   single-class exception matching helper for ``MemoryError`` instead of
   the ``PyErr_GivenExceptionMatches`` C-API call.

-  **Optimization:** Quick call helpers used by each module are now
   tracked and declared only in that module's generated code instead of
   a global ``__helpers.h``, so adding or removing a module-specific
   call signature no longer invalidates the C cache for unrelated
   modules.

-  **Optimization:** Module lookup by name now uses a name-indexed
   dictionary of active and done modules instead of scanning both sets
   for every lookup.

-  **Optimization:** Added a hard import node for
   ``pkgutil.iter_modules`` that enumerates compiled packages from the
   loader entry table directly, and uses ``pkgutil.get_importer`` for
   regular paths. Internal loader modules stay out of the ``sys.path``
   hook.

   .. code:: python

      import pkgutil
      import some_package

      list(pkgutil.iter_modules(some_package.__path__))

-  **Optimization:** Dictionary item lookups now use the cached string
   hash and the concrete string hash slot for exact string and unicode
   keys, avoiding generic hash dispatch in the common case.

-  **Optimization:** General function calls now avoid tuple creation for
   zero and one argument calls, call compiled functions directly through
   their C entry points, and use the compiled function call helpers for
   Python functions before vectorcall.

-  **Optimization:** Iterator direct access replacement now records
   usages, releases, and deletions on the assignment trace and rewrites
   them after the pass instead of mutating the tree during iteration.
   The iterated-value temp variable is only allocated when direct access
   is possible, so cloning during trace collection produces a working
   state.

-  **Optimization:** ``os.path.join`` calls now collapse a single exact
   string argument and drop preceding relative paths once an absolute
   path is seen. The remaining calls use the generic C API code
   generation.

-  **Optimization:** Added ``Nuitka_Object_IsSubclass()`` with fast type
   and Python 2 old-style class paths, falling back to abstract subclass
   checks. It is used for exception matching, ``issubclass``, and
   unbound methods, and ``__subclasscheck__`` is in the default constant
   population.

-  **Optimization:** Unpacking checks now use the iterated value
   directly for too-many-values checks, with ``UNPACK_ITERATED_CHECK``
   and ``LOOKUP_SUBSCRIPT_CONST_FOR_UNPACK``. Iterator shapes and direct
   subscript unpacking were improved, including version-specific
   too-short and too-many error messages.

   .. code:: python

      try:
          a, b = [1, 2, 3]
      except ValueError as e:
          print(e)  # too many values to unpack (expected 2)

      try:
          a, b = [1]
      except ValueError as e:
          print(e)  # not enough values to unpack (expected 2, got 1)

-  **Optimization:** Added tri-state ``any()`` folding for generic,
   list/tuple, and range iteration handles. Exact string, bytes,
   bytearray, and range shapes are now treated as non-raising for
   ``all()`` and ``any()``.

-  **Optimization:** Function inlining is now scheduled as delayed work
   instead of mutating the tree during trace collection, and call
   details are derived from the call node.

-  **Optimization:** Exposed ``LOOKUP_SPECIAL_NO_ERROR()`` from the
   attribute helpers for reuse, avoiding duplicate special lookup code.

-  **Optimization:** Added ``Nuitka_PyObject_LengthHint()`` with the
   CPython semantics, avoiding a C-API call for length hints.

-  **Optimization:** Added ``Nuitka_PySequence_Check()`` implementing
   CPython's sequence check without a shared library call, used for
   iteration, exception group notes, and in-place sequence additions.

Anti-Bloat
==========

-  **Packages:** Avoided following ``z3`` from ``tilelang`` and from
   ``torch.fx.experimental``, where it is only checked for being
   installed, or used for debug translation validation that serving does
   not need.

-  **Packages:** Avoided ``cython`` usage in ``zmq.backend.cython._zmq``
   when ``setuptools`` is not used.

-  **Triton:** Replaced the ``triton_key`` computation with the value of
   the build environment.

-  **Packages:** Allowed ``setuptools`` where Triton kernels and
   in-place extension builds require it, and dropped ``tilelang`` and
   heavy test-only ``torch`` modules from serving builds.

-  **Packages:** Avoid docstring dependencies and set
   ``TORCH_COMPILE_DISABLE`` for vLLM serving, worked around empty
   ``entry_points()`` truth values, and replaced the forked subprocess
   model inspection in ``vllm.model_executor``.

-  **Telethon:** Disabled docstrings for ``telethon`` and avoided
   following its optional ``PIL`` dependency in
   ``telethon.client.uploads``, which is only used for image thumbnails.

-  **Dill:** ``dill`` removals for ``depyf`` and ``torch`` are now only
   applied when the ``dill-compat`` plugin is not enabled, the
   ``datasets`` serialization check is a warning instead of an error,
   and the ``sglang`` datasets removal only applies to direct imports.

-  **Packages:** Replaced the CLI entry point import of ``httpx`` and
   ``httpx2`` with an ``ImportError`` and avoided following their
   ``_main`` modules, since the command line support pulls in ``click``,
   ``rich``, and ``pygments`` unnecessarily.

-  **Packages:** Replaced the ``pydoc_data`` module docs import in
   ``pydoc`` with an ``ImportError`` on Python 3.13 and later, removing
   the module documentation data used by the doc locator.

-  **Packages:** Avoided the macOS, Windows, and OpenSSL-specific
   implementations of ``truststore`` on platforms where they are not
   used.

-  **Packages:** Avoided following ``asyncio`` from
   ``typing_extensions`` before Python 3.12, where it is only used for
   deprecated coroutine wrappers.

-  **Packages:** Fixed the ``zope.interface`` anti-bloat rules for its
   test decorators, which replaced the decorated function with one
   returning ``None``. The decorators now keep the decorated function.

-  **Dask:** Avoided auto-following ``distributed`` from the ``dask``
   package, while allowing ``dask.distributed`` to follow it again,
   since that shim requires it. An ``allow`` value now overrides a
   parent module's ``no-auto-follow`` rule, and a module's own
   submodules are no longer suppressed.

-  **Dask-ML:** Avoided importing ``distributed`` only for its version
   in ``dask_ml._compat``, and avoided the eager model selection import.

-  **Packages:** Anti-bloat configuration matching now applies
   ``frame_locals`` patterns as part of the filter, restricts
   ``conditional-auto-follow`` to modules that can add suppressed
   namespaces, and uses the common configuration helpers for package
   system DLLs, pre/post import code, and environment overrides.

-  **Dask:** Avoided auto-following ``distributed`` and
   ``dask.distributed`` from ``fsspec``, ``joblib``, and ``xarray``,
   with helpful errors when their optional Dask transaction or backend
   is used without ``distributed``.

-  **Packages:** Removed the ``_json`` avoidance rules for
   ``json.decoder``, ``json.encoder``, and ``json.scanner``, since the
   fallback pure Python implementation can be much slower and the
   performance loss would not be discovered by users.

-  **Anti-Bloat:** Fixed the ``_distutils_hack`` replacement typo
   ``Mone`` to ``None``, so the distutils warning function is actually
   disabled.

Organizational
==============

-  **Debian:** Fix, the ``py2dsc`` based Debian packaging on mounts that
   report all files as executable, e.g. container builds using Windows
   shares, gave the copied Debian config files the executable bit, and
   debhelper then executed ``nuitka.install`` instead of reading it,
   which failed. The executable permission is now removed from the
   copied files, keeping only ``rules`` executable. (Fixed in 4.3.1
   already.)

-  **Docs:** Documented Clang as the default compiler on OpenBSD in the
   Developer Manual, matching the compiler settings that already forced
   it there. (Fixed in 4.3.2 already.)

-  **Docs:** Expanded the Developer Manual's CPython API to Nuitka
   helper mapping table with more helpers, ownership and precondition
   details, generated helper families, and version-specific internals
   for 3.13 and 3.14.

-  **Actions:** Fix, the retry for the initial compilation that
   downloads compilers was only done on macOS, so transient runner
   failures on other systems failed the workflow. It is now used on all
   operating systems, and the produced files are cleaned up before each
   attempt. (Fixed in 4.3.3 already.)

-  **UI:** Error and warning messages now name the actual compilation
   mode, e.g. ``app`` or ``onefile``, instead of saying ``standalone``
   as the problematic part of the mode. Or package rather than module
   mode.

-  **Quality:** The pre-push hook now also runs ``codespell`` on changed
   Python, C, RST, text, template, and Markdown files unless disabled at
   install time.

-  **Quality:** ``autoformat`` now sorts, de-duplicates, and fills
   ``spell-checker: ignore`` word lists, merging consecutive plain lines
   up to the line length.

-  **Quality:** Private pip tools now fall back to the private pip space
   when an installed package raises any exception during import, not
   only ``ImportError``. When the private space contains both
   ``site-packages`` and ``dist-packages`` layouts, the layout of the
   Python that runs pip, and the one a tool binary belongs to, are
   preferred on ``PYTHONPATH``.

-  **Debugging:** GCC and Clang builds now enable ``-Wshadow``, so
   accidental variable shadowing is detected during regular builds
   instead of only in later MSVC CI runs.

-  **Zed:** The editor configuration now excludes generated and build
   artifacts from file scanning and restricts basedpyright diagnostics
   to open Python files.

-  **Watch:** The watch tool now passes ``--update-check=never`` to
   Nuitka, avoiding update check noise for its test compilations.

-  **Watch:** The watch tool now records the case version and case file
   hash in its reports, so a changed version triggers recompilation.
   Build directories are removed after execution via
   ``--remove-output``.

-  **Quality:** Updated all tools to the latest versions, including
   ``black`` 26.10.1, ``isort`` 9.0.2, ``yamllint`` 1.38.0,
   ``clang-format`` 23.1.3, ``codespell`` 2.4.3, ``pylint`` 4.1.3, and
   ``astroid`` 4.3.4, and split the ``jsonschema`` and ``tomli``
   requirements by Python version.

-  **Actions:** Updated the GitHub Actions to ``actions/checkout@v7``,
   ``actions/setup-python@v7``, and ``actions/upload-artifact@v7`` for
   Node.js 24 support, and replaced ``ilammy/msvc-dev-cmd`` with
   ``TheMrMilchmann/setup-msvc-dev@v4``.

-  **Quality:** PyLint is now used from the global environment when the
   installed versions of ``pylint`` and ``astroid`` match the required
   ones, without prompting for downloads. The existing private pip space
   is consulted even without download permission, and a missing PyLint
   is now an error instead of a silent success.

-  **RPM:** Fix, the spec file conditions for Fedora and RHEL Python2
   packages were also true on openSUSE 16, where the Fedora and RHEL
   macros are unset. The conditions are now guarded so they only apply
   when ``suse_version`` is below 1600.

-  **Quality:** Consolidated the MSVC warning flags so ``/W4``, the
   intentional-construct suppressions, and ``/WX`` are applied as a set
   when C compiler warnings are made errors in debug mode, and
   ``-Wno-unused-but-set-variable`` is selected by compiler mode and
   version.

-  **Debian:** Added ``python-atomicwrites`` to the build and runtime
   dependencies where ``base-files`` does not provide it, and moved the
   source copy and permission fixup for Debian builds into shared code
   used by both the regular and the mentors packaging, so permission
   fixups also apply to mentor builds.

-  **Debian:** The WSL clock is now synchronized before a Debian package
   build starts, since clock skew breaks builds and package repository
   signatures.

-  **Quality:** ``codespell`` now accepts the git arguments of the other
   quality tools and uses the git paths by default, and shell pattern
   expansion is shared through ``resolveShellPatternsToFilenames``.

-  **Quality:** The ``-Wcast-function-type-strict`` suppression is now
   only used where the compiler actually supports the warning instead of
   for all Clang versions, avoiding warnings on older Clang.

-  **Quality:** Pyright now targets Python 3.15 and ignores vendored
   ``inline_copy`` code.

-  **Actions:** The testing workflow now uses ``actions/setup-python``
   for Python 3.15 on Linux too, and includes Python 3.15 in the macOS,
   Windows, and Windows ARM matrices.

-  **Release:** The OSC upload now runs the documentation linting
   through the repository tool with download support, and builds the
   source distribution in its virtualenv, so it no longer depends on the
   system installation. The RPM source archive name now uses the
   lowercase ``nuitka`` prefix.

-  **Quality:** The VS Code, Zed, and Ruff configurations now exclude
   and ignore the ``tests`` directory, instead of only the CPython test
   copies.

-  **Quality:** The clangd checker now uses the private pip space
   binary, disables background indexing, has a check timeout, and
   reports internal clangd failures. The ``.clangd`` configuration is
   generated independently of compiler detection and no longer defines
   the unused Windows ``UNICODE`` macros.

-  **Project:** Expanded the agent rules and Developer Manual with
   architecture, planning, comment and docstring conventions, Python 2
   compatibility, and verification guidance, and updated the OpenCode
   watcher configuration to ignore test copies, build artifacts, caches,
   and virtual environments.

-  **Quality:** Added Windows ``.cmd`` launchers for the quality and
   code generation scripts, which locate Python through ``PATH`` or the
   VS Code alias file, and the ruff checker now accepts explicit paths
   or defaults to ``nuitka/``.

-  **UI:** Corrected the inverted help text of the
   ``--not-installed-is-no-error`` options in the PyLint and Pyright
   checkers, which described them as insisting on the tools being
   installed.

-  **UI:** Installed Python interpreters for the same version are now
   sorted with 64-bit ones first, detected by asking each candidate for
   its pointer size, and path order is kept for equal architecture.
   Tools that select an installed Python, e.g. ``nuitka-watch``, could
   previously pick the 32-bit installation when both architectures were
   installed, which has less address space and for which some packages
   provide no 32-bit wheels.

-  **Quality:** ``codespell`` now ignores third-party ``inline_copy``
   files, and no matching files are reported as an informational message
   instead of an error.

-  **Watch:** The watch tool can now automatically accept plugin
   influence records, removed modules and distributions, removed search
   paths, and removed ``Pipfile.lock`` packages, and the new
   ``--accept-all`` option enables all automatic acceptance options.

-  **Release:** The release and PyPI scripts now install
   ``restructuredtext_lint`` and ``pygments`` into the private pip space
   when needed, with ``--assume-yes-for-downloads``, instead of
   requiring the development requirements.

-  **Watch:** The watch tool now detects whether the watched Nuitka is
   standard or commercial and keeps benchmark results in separate
   directories, so runs can co-exist in the same repository.

-  **Quality:** ``black`` now skips ``_2.py`` and ``_27.py`` test
   variants automatically, so new Python 2 tests need no explicit skip
   entries.

-  **Quality:** The ``ruff`` checker now runs from the private pip space
   with version validation and Windows support, instead of requiring a
   globally installed ``ruff``.

-  **Quality:** Launcher scripts for quality and testing tools now
   return the result of ``main`` through ``sys.exit``, so failures are
   visible to CI and callers instead of always exiting successfully.

-  **Quality:** A pre-commit check now rejects accidental executable bit
   changes unless explicitly marked as intended with
   ``GIT_COMMIT=unchecked``, and the ``.cmd`` helpers were normalized to
   mode 644.

-  **Quality:** The Zed formatter now goes through Git's POSIX shell
   wrapper, which uses the ``.cmd`` launcher on Windows and the native
   script elsewhere.

-  **Watch:** The watch tool now records a hash of
   ``NUITKA_EXTRA_OPTIONS`` in the report and recompiles when it
   changes, falling back to the recorded command line for older reports.

-  **Watch:** The watch tool now sets ``LC_ALL`` and ``LANG`` to ``C``
   and ``VSLANG`` to ``1033``, so compiler output is not localized and
   ``pipenv`` does not warn about a missing ``LANG``, making compilation
   reports reproducible regardless of the developer's locale.

-  **Project:** Clarified the comment and work-in-progress rules to
   preserve existing TODOs, disabled code, and commercial plugin
   replacement-hook comments, while still removing debug prints and dead
   code.

-  **Project:** Clarified that every file in ``.agents/rules/`` must be
   read and the list updated when rules change, and that skills are
   referenced by name rather than path.

-  **Quality:** The ``clangd`` checker now includes ``nuitka/plugins``
   by default and skips Windows-only sources by folder, prefix, or
   suffix on other platforms.

Tests
=====

-  **Windows:** Fix, runtime tracing used the Dependency Walker module
   tree, which resolves names through the search order and includes
   delay loaded DLLs that were never used, so files could be reported as
   loaded that never were. It now uses only the profiling log, with
   ``PATH`` search disabled via a Dependency Walker configuration file,
   which also makes the tracing substantially faster by not scanning
   ``PATH``, and the GitHub Actions workarounds for modules found there
   are no longer needed. (Fixed in 4.3.2 already.)

-  Ignored GCC LTO ``make`` warnings about files with modification times
   in the future in output comparisons, since they are caused by clock
   skew in the environment and are not relevant to the test result.
   (Fixed in 4.3.5 already.)

-  The test runner now records the current test and marks it as failed
   when an error is reported through the runner code separately, so such
   failures are no longer missed.

-  Windows-only tests are now recognized by their ``Win`` or
   ``windows_`` name prefix and skipped on other systems, instead of
   listing every such test explicitly.

-  Extended the nested namespace package tests to cover
   ``pkgutil.iter_modules`` and ``pkgutil.walk_packages`` on compiled
   packages inside namespace packages.

-  Extended the Python 3.14 annotation tests to cover
   ``annotationlib.Format.FORWARDREF`` calls on class and method
   ``__annotate__`` functions.

-  Extended the power operator tests with a literal base to cover
   underflow and subnormal results at run time.

-  Tests now honor ``--mode=standalone`` and ``--mode=onefile`` from
   ``NUITKA_EXTRA_OPTIONS``, removing them before passing options to
   Nuitka, so test setups can select the compilation mode without
   duplicating it.

-  Added ``nuitka.tools.testing.Coverage`` with shared coverage command
   wrapping and publishing. Coverage data in SQLite format is now
   normalized in the database, and the CPython comparison, optimization
   tests, and test runner use the helper.

-  The test runners now report whether the tested Python has the GIL
   enabled, so free-threaded interpreters are distinguishable in
   outputs.

-  Output comparisons now allow process ID differences in test support
   temporary names, matching the normalization already done for ``/tmp``
   and Windows temp files.

-  The CPython results cache is now written to a temporary file and
   moved into place atomically, so a crash cannot leave a truncated
   cache file. Damaged cache files are reported and the results
   recalculated.

-  Reference count checks now use the object based count for
   free-threaded builds before Python 3.14, where deferred reference
   counting makes ``sys.gettotalrefcount()`` unreliable, while debug
   builds with the GIL and Python 3.14+ free-threaded builds keep the
   faster total count.

-  Output comparisons now strip the CPython 3.15 hint about site
   initialization being disabled from import errors, since Nuitka's
   subinterpreters inherit the delayed site import state.

-  Extended the dictionary structure tests with same-value update checks
   and C helper operations through a test plugin, and added a standalone
   concurrency harness that links the dictionary helpers and drives
   shared dictionaries from native threads.

-  The package test runner now falls back to ``__init__.py`` for project
   options when a package directory has no ``__main__.py``, uses
   per-test ``--mode=module`` project options, and the top level
   attributes entry point is now actually tested.

-  The PGO test runner now recognizes ``--mode=app-dist`` and locates
   the binary from the compilation report, and a standalone data files
   PGO test was added.

-  The PyQt6 tests now use app distribution mode, the macOS skip was
   removed, and a Qt WebEngine frameworks regression test was added.

-  Test requirements now include the exception in the skip reason when a
   ``nuitka-skip-unless-expression`` fails, instead of always reporting
   that it evaluated to false. Tk standalone tests require ``TkVersion``
   so a partially removed tkinter is skipped with a useful reason.

-  The scheduled kill callbacks in the CPython comparison now bind the
   process per iteration, so an old timer cannot kill a later process.

-  Output comparison now accepts ``?`` line numbers in tracebacks, as
   produced by some generated code.

-  Added coverage for attribute access on a walrus target used on the
   right side of a boolean operation.

-  Test discovery now detects macOS-only tests by suffix as well as
   prefix, and output comparison normalizes Windows 8.3 short paths in
   tracebacks and import output.

-  The CPython comparison now runs ``.cmd`` wrappers on Windows and
   ``.sh`` wrappers elsewhere when present, prefixes bare names, and
   removes the wrapper files afterwards.

-  Output comparison now normalizes ``cannot import name`` paths
   independently of the exception class.

-  Output comparison now normalizes escaped Windows paths in
   ``WarningMessage`` reprs and the variable ``[N chars]`` truncation
   count.

Cleanups
========

-  Removed the obsolete ``CodeObjectsMixin`` and its
   ``getCodeObjectHandle`` methods; code generation now calls
   ``getCodeObjectAccessCode`` directly.

-  Moved the Python installation prefix helpers from ``PythonVersions``
   into the new ``PythonPrefixes`` module, removing cyclic dependencies.

-  **Progress:** Progress bars now use a ``withProgressBar`` context
   manager for C source generation, DLL copying, and DLL detection,
   ensuring they are closed on errors.

-  Removed the fallback for unbound local errors without a frame, which
   is no longer reachable and now asserts instead.

-  **LSP:** Added missing includes and configured ``.c`` and ``.h``
   files as C in clangd, reducing spurious diagnostics.

-  Removed the unused ``DICT_GET_ITEM_WITH_HASH_ERROR0`` and
   ``MODULE_NAME0`` helpers, converting their remaining callers to the
   new-reference variants and updating the Developer Manual mapping
   table.

-  Added ``getPathWithForwardSlashes`` and use it for git paths, IDE
   configuration, and adapted Python header filenames, avoiding
   replacement of backslashes that are valid filename characters on
   MSYS2 flavor.

-  Added ``NUITKA_UNREFERENCED_PARAMETER`` macro for intentionally
   unused C parameters and marked the onefile fatal error helpers and
   the corruption abort helpers as non-returning with
   ``NUITKA_NO_RETURN``, dropping unreachable returns.

-  The ``PYTHONPATH`` separator in ``callExecPython`` now uses
   ``getEnvironmentPathAdded``, so the platform path separator is used
   on Windows too.

-  **Python 2.6:** Added ``_PyObject_GC_IS_TRACKED`` and
   ``_PyObject_GC_MAY_BE_TRACKED`` equivalents, so GC tracking code no
   longer needs version-specific dummy checks.

-  Warning filters for ``DeprecationWarning`` and ``SyntaxWarning``
   moved into ``nuitka/__init__.py``, so all tools importing Nuitka
   modules get them automatically, and the ``withNoSyntaxWarning``
   helper was removed.

-  Child processes now receive an explicit copy of the environment with
   added paths, using ``getEnvironmentWithPathAdded``,
   ``getPrivatePipSitePackagesEnvironment``, and ``getExecutablePath``
   with ``extra_dir``, instead of temporarily modifying ``os.environ``.

-  Moved the experimental feature indications into
   ``nuitka.options.Experimental``, a low-level module without
   dependencies, avoiding import cycles with distribution and execution
   helpers.

-  Removed the ``no-iterator-optimization`` experimental flag, which was
   never needed to disable the indexable iterator unpacking
   optimization.

-  Built-in type method helper generation now uses versioned parameter
   specs collected in ``Common``, with version specific conditions in C
   and version specific specs in the attribute node templates.

-  Cleaned up comments and docstrings across the runtime, freezer,
   installer, option, target, tool, and utility modules, in build and
   code generation code, in AST and optimization code, and in the plugin
   hook documentation, removing code narration, stale comments, and
   restatements of the code.

-  Generated classes and helpers no longer emit ``Generated from ...``
   boilerplate or duplicated method docstrings, and TODOs are kept in
   the templates instead of being generated into the code.

-  Builtin keyword-only arguments are now passed as keywords to
   optimized builtin node constructors, and the ``sentinel`` extractor
   maps its ``repr`` argument to the ``repr_value`` child.

-  Removed the duplicate Python2 ``bytes.decode`` spec.

-  Further cleaned up comments and docstrings across optimization, tree,
   specification, and finalization modules, including the locals
   dictionary construction code and the slice shape mixin description.

-  Used the compile-time constant type accessor for unicode key checks
   and the shared ``EllipsisType`` for pickle dispatch.

-  The try/finally node builders now assert the Python versions they are
   used for, and the Python 3 path calls the common builder directly
   instead of going through the Python 2-only wrapper.

-  Future imports and the future spec are now restored and cleared in a
   ``finally`` block after building a module, and other ``RuntimeError``
   exceptions are re-raised instead of being swallowed.

-  Removed restating comments and replaced stale or overly long
   docstrings with concise descriptions of non-obvious contracts across
   the build system, C runtime, and code generation.

-  Parameter specs now validate that argument names are tuples or lists
   of strings, and the ``splitlines`` specs were corrected to pass
   tuples.

-  Attribute lookup helpers are now generated from a specialization
   template, so the duplicated lookup logic is maintained consistently.
   The generated bool and int helpers now match ``hasattr`` semantics,
   clearing only ``AttributeError`` where required and returning the
   documented values.

-  Node classes now require all bases to be actual classes derived from
   ``object``, so slot checks apply to all of them.

-  Removed stale tooling: the mercurial autoformat exclusion, the
   obsolete ``macos_bundle_as_onefile`` schema entry, and the
   ``update-doc.py`` documentation sync tool.

-  Added braces to C conditionals, removed duplicate checks after
   infallible dictionary updates, and dropped an unreachable global
   constant case.

-  Plugin YAML configuration values are now yielded only once per
   recursive lookup, and duplicate list entries are rejected by the
   schema.

-  **Debugging:** The experimental toggles that disable the vectorcall
   slot, vectorcall usage, and uncompiled function call optimization now
   consistently gate all their uses, and the manual vectorcall fallback
   was removed.

-  Enabled additional ``ruff`` checks for boolean simplification,
   collection construction, dictionary iteration, string prefixes, and
   static string splitting, and applied the mechanical fixes.

-  Renamed ``once_decorator`` to ``onceDecorator``, replaced ``re.S``
   and ``re.M`` with ``re.DOTALL`` and ``re.MULTILINE``, and added the
   missing ``compiled_module.h`` header for IDE parsing of the module
   object layout.

-  Removed dead clcache code.

-  **Plugins:** YAML configuration helpers now return ``YamlConfigItem``
   and ``YamlConfigKeyValue`` named tuples, the ``options`` section uses
   a direct list of checks, and ``when`` is no longer accepted in
   ``variables`` and ``constants`` sections, since those are always
   defined and lazily evaluated elsewhere. The schema, formatter, and
   nanny plugin were updated.

-  Removed disabled abort checks and an unused manual long-zero
   stripping helper, simplified a debug variable-merge assertion, and
   corrected the YAML inline-copy docstring.

-  The Python 2 ``execfile`` optimization now uses
   ``makeExpressionBuiltinsOpenCall()`` with all optional arguments
   instead of constructing the open call node directly.

-  **Plugins:** Missing DLL checks now return a ``MissingDLLDecision``
   with tri-state ``decideAbstain()`` and optional reasons for
   ``decideYes()``, instead of a bare tuple.

-  Node classes now validate cloning interfaces: ``named_children``
   requires ``getCloneArgs()``, ``node_attributes`` requires
   ``getDetails()``, and required non-child parameters need details.
   Function and module cloning details were filled in, and unused
   ``makeCloneShallow()`` was removed.

-  Removed the duplicate module-level ``redactCommandLineArg`` helper
   and import it from the hooks module instead.

-  **Quality:** Generated IDE-only include blocks now keep dependent
   includes after the prelude, a missing iterator include and the
   ``FLY002`` ignore were added, and ``MAKE_LIST`` preallocation is
   documented.

Summary
=======

This release pronounces Python 3.15 as officially supported and adds
initial, experimental support for Python 3.16, while continuing to close
compatibility gaps for Python 3.14 and 3.15, including deferred
annotations, template strings, exception message formats, and keyword
argument errors.

Cross compilation is now possible on an experimental basis, with the new
``nuitka.targets`` package, the ``--target`` option for ``wasm32-wasi``
and ``i686-w64-mingw32``, and a target Python broker for compile time
evaluation. Compiled programs can also be built and run with
free-threaded Python builds, which remain experimental.

Onefile mode gained an ``overlay`` resource mode that attaches the
payload to the executable and avoids the Windows PE file size limit, and
its payload now starts with a table of contents for validation without
decompression. ``--module-force-namespace`` makes module names and
packages compile time constants, and containers can now use a different
Python version than the host.

Runtime compatibility was again improved for generators, coroutines, and
async generators, which now keep their handled exception state and
convert ``StopIteration`` subclasses, while coroutines and async
generators also release their locals on return. Many reference counting,
arithmetic, and C-API corner cases were corrected. Optimization work
continues with faster dictionary operations, trace collections, frame
caching, module loading through the loader entries, and more specialized
generated calls.

Package support was extended for ``vLLM``, ``SGLang``, ``triton``,
``astropy``, and others, a new ``numba`` plugin handles JIT decorated
functions and bytecode compilation, and ``PyQt6`` now works on macOS.

All in all, Nuitka now covers a wider range of Python versions and
target platforms than ever, with the experimental features laying the
groundwork for the next release.

********************
 Nuitka Release 4.3
********************

This release adds many new features and corrections with a focus on
experimental Python 3.15 support, the frame locals proxy implementation
of Python 3.13, and optimization of iterator unpacking.

Bug Fixes
=========

-  Fix, comparisons and add or subtract operations of Python ``long``
   values with C ``long`` operands could produce incorrect results.
   (Fixed in 4.2.1 already.)

-  **Python 3.14:** Fix, deferred annotations did not work with hard
   import names, e.g. ``io.BytesIO``, since those were unnecessarily
   generated as ``__import__`` calls, now we detect the need for it.
   (Fixed in 4.2.1 already.)

-  **Python 3.14:** Fix, the
   ``--devel-no-bytecode-to-compiled-fallback`` option was not honored
   when source generation for an ``__annotate__`` function failed, where
   the fallback to compiled code happened anyway. (Fixed in 4.2.1
   already.)

-  **Python 3.14:** Fix, source generation for ``__annotate__``
   functions did not handle closures, constants, and calls correctly.
   Closure variables were then rejected to fall back to compiled code,
   and values like non-finite floats, empty sets, and types from modules
   are rendered as valid source. (Fixed in 4.2.1 already.)

-  **Plugins:** Fix, nested uses of the ``forkserver`` context were not
   working. (Fixed in 4.2.1 already.)

-  **Compatibility:** Fix, conditional expressions did not decide their
   type shapes from the branches properly, which could lead to wrong
   optimization of list appends and subscript operations. (Fixed in
   4.2.2 already.)

-  **Compatibility:** Fix, keyword arguments created from ``str``
   subclass instances were rejected, since the check compared the exact
   type instead of allowing subclasses. (Fixed in 4.2.2 already.)

-  **Windows:** Fix, the ``MinGW`` variant of **MSYS2** now links the
   compiler runtime statically, avoiding a runtime dependency on e.g.
   ``libwinpthread-1.dll``, which also fixes module mode requiring that
   DLL. (Fixed in 4.2.2 already.)

-  **Windows:** Fix, adapting Python header files did not work on
   ``MinGW`` variant of **MSYS2** yet. (Fixed in 4.2.2 already.)

-  **macOS:** Fix, newer Xcode versions only ship tools like
   ``install_name_tool``, ``lipo``, ``nm``, and ``otool`` as ARM64
   binaries, which fail to run in an ``x86_64`` translated process.
   These are now invoked with ``arch -arm64`` as needed, and the same
   for the C compiler and ``ccache``. (Fixed in 4.2.2 already.)

-  **Debian:** Fix, onefile mode was no longer usable when the ``zstd``
   inline copy is absent, e.g. in the official Debian package, since the
   system ``zstd`` and ``zlib`` are now linked statically instead.
   (Fixed in 4.2.2 already.)

-  **Installer:** Fix, Linux installer creation crashed in onefile mode,
   which it is not designed for, now informs the user that
   ``--mode=app-dist`` (or ``--mode=standalone``) mode is required.
   (Fixed in 4.2.2 already.)

-  Fix, when outline functions were removed, e.g. class bodies that
   raise, the variable tracing for them was not properly undone, so the
   value traces could become inconsistent.

-  Fix, cloned outline functions did not copy the variables they take
   from the enclosing scope, so the clones could lack closure variables,
   if they got removed in the other variant.

-  Fix, the context manager for directory changes only restored the
   previous directory on success, now it does so also on errors, which
   the ``nuitka-watch`` tool pip retries depends on.

-  Fix, recursion decisions for modules restored from the bytecode cache
   could differ from a cold cache, since the excluded module names were
   derived from the decision cache rather than the module usages.

-  Fix, temporary variable names in cloned outline functions, e.g. from
   comprehensions in ``finally`` blocks, could collide with the ones of
   the original, giving wrong results potentially.

-  Fix, async generator expressions had a code object kind matching that
   of a plain generator, which could give incorrect behavior for them.

-  Fix, the generator heap space using for storing temporary values
   during ``yield`` was limited to a hard coded 1024 bytes, which could
   overflow and crash for very complex generators, now the exact needed
   size is captured, which also reduces context memory for most running
   generators.

-  Fix, dictionaries put into containers were not escaped, so mutating a
   constant dictionary through the container could corrupt compile time
   decisions made for it, if they got modified through the container
   access.

-  Fix, ``visitTree`` recursed once per node, so very deep node trees
   could exceed the Python recursion limit and raise ``RecursionError``
   during finalization, variable closure and inlining, they are now
   visited iteratively.

-  Fix, the traceback of exceptions thrown into not yet started
   generators, coroutines, and async generators was not preserved, the
   frame is now added to an existing traceback, and the traceback of an
   exception instance that is thrown is used when none is given.

-  Fix, the import scan for ``--python-flag=-m`` searched the main
   script directory before the current directory, while CPython searches
   the current directory first in module mode.

-  Fix, keyword arguments that built-ins do not accept, e.g.
   ``sorted(iterable=...)`` or ``zip(iterables=...)``, were not rejected
   like CPython does.

-  Fix, ``getattr(obj, name, default)`` returned the default for any
   exception raised by the attribute lookup and left other exceptions
   set, which could later surface as a ``SystemError`` from an unrelated
   call, and now only an ``AttributeError`` gives the default.

-  Fix, return exits were generated for functions and outlines whose
   returns cannot complete, e.g. inside a ``finally`` block that raises,
   which is now determined with a ``mayReturn`` check first. This avoids
   dead code generated, that the C compiler might warn about.

-  Fix, return values that were prevented from an actual return, e.g. by
   a ``finally`` block or context manager exit that raises, were leaked,
   and now the exception exits release them, including breaks and
   continues from return handlers.

-  Fix, extra directories from the ``global-sys-path`` package
   configuration were only registered late, so packages they enable
   could be cached as not found by other modules, they are now added as
   soon as the providing module is recursed, with import caches flushed
   when new paths are added.

-  Fix, build time imports for compile time computations, e.g. metadata,
   could import a different module than the import scan found for the
   build, or even none at all when it is only in a directory the import
   scan knows, now the containing directory of the found module is
   temporarily prepended to ``sys.path`` making sure it matches.

-  Fix, compile time results of ``importlib.metadata.entry_points`` had
   truth value for empty result, and as a result branches checking that
   were taken unexpectedly.

-  Fix, distribution metadata, e.g. included with ``include-metadata``,
   was bound only to the first top-level package and silently dropped
   when that one was not included, now any included package of the
   distribution can serve that purpose, and metadata of a distribution
   without any included package gives an explicit error.

-  **Python 2:** Fix, class bodies gave the internal line number in
   tracebacks instead of the class statement line that CPython reports.

-  **Python 3.5+:** Fix, generators decorated with ``types.coroutine``
   were not awaitable, since the compiled generator type did not
   implement the ``__await__`` slot, which returns itself for iterable
   coroutines now, and raises the matching ``TypeError`` otherwise.

-  **Python 3.5+:** Fix, two phase initialization of extension modules
   below compiled packages was not working, as their module definition
   was not executed, which e.g. left ``gi._gi`` without its attributes.

-  **Python 3.5:** Fix, the runtime YAML checks used exact ``dict`` type
   comparisons, which failed for the ordered dictionaries used before
   Python 3.6, giving errors for valid configurations.

-  **Python 3.6+:** Fix, the ``__classcell__`` value was set through the
   dictionary API, which is wrong when the class namespace is a custom
   mapping returned by the ``__prepare__`` method, and is now set
   through the mapping interface like the class body does.

-  **Python 3.7+:** Fix, asynchronous generator expressions inside
   synchronous generator expressions were detected as making the outer
   expression asynchronous as well, while only the inner scope is
   asynchronous.

-  **Python 3.7+:** Fix, namespace packages did not set ``__file__`` to
   ``None`` like CPython does since that version, which could make
   detecting namespace packages already loaded at compile time differ.

-  **Python 3.7+:** Fix, the UTF-8 mode is now auto-enabled for the
   ``C`` and ``POSIX`` locales like CPython does, avoiding broken
   non-ASCII paths there, and command line arguments are decoded with
   surrogate handling.

-  **Python 3.8+:** Fix, assignment expressions inside generator
   expressions bound their target in the module when the enclosing
   function did not otherwise use the name, since it had no such
   variable, now the target is made a variable of the enclosing
   function.

-  **Python 3.10+:** Fix, duplicate constant keys of mapping patterns
   were not rejected at compile time, duplicate non-constant keys were
   not checked at match time, and class pattern matching leaked
   references in some cases.

-  **Python 3.11+:** Fix, the ``except*`` support was incomplete and
   barely usable, now each handler is matched against the remaining
   exception group in sequence, the match is published as the current
   exception for ``sys.exc_info()`` and a bare ``raise``, exceptions
   raised by handlers are collected, and the unhandled remainder is
   raised again with the matching context.

-  **Python 3.11+:** Fix, the ``eval`` built-in did not accept
   ``globals`` and ``locals`` as keyword arguments that Python 3.13
   allows, while for ``exec`` these arguments are positional only in
   Python 3.11 and 3.12, which is now enforced as well.

-  **Python 3.11+:** Fix, when the frame free list was full, releasing a
   frame could crash, since the interpreter frame linkage was cleared
   only after the frame was released.

-  **Python 3.12:** Fix, type variables of a class had the wrong scope,
   which put them into the class dictionary instead of an enclosing
   scope, they now get a dedicated scope, making them usable from
   methods and bases, but not visible as class attributes.

-  **Python 3.12:** Fix, threading could dead lock, since the evaluation
   breaker did not consider work indications of the main thread.

-  **Python 3.12+:** Fix, the ``__bound__`` of type variables was always
   ``None``, since the bound was not used when creating them.

-  **Python 3.12+:** Fix, the awaitables of ``aclose()`` and
   ``athrow()`` of asynchronous generators were not closed when they
   terminated the generator, so reusing them gave ``StopIteration``
   instead of the matching errors, and for Python 3.13 and higher,
   ``asend().close()`` and ``athrow().close()`` now use
   ``throw(GeneratorExit)``.

-  **Python 3.12+:** Fix, the ``__module__`` attribute of type
   variables, parameter specifications, and type variable tuples was
   wrong, since compiled frames lack the function object for the runtime
   to determine it from, which is now patched.

-  **Python 3.12+:** Fix, the patched ``sys._getframemodulename`` looked
   up ``__name__`` as an attribute of ``f_globals`` instead of a
   dictionary key, required the depth argument although it is optional,
   and registered a wrong method name.

-  **Python 3.12+:** Fix, the bound of type variables was evaluated
   immediately, instead of only when ``__bound__`` is accessed, which
   could run expressions too early, especially in classes.

-  **Python 3.13:** Fix, the new internal ``_IncompleteInputError``
   exception was not supported, e.g. when used in tuples of caught
   exception types.

-  **Python 3.14:** Fix, template strings had their literal parts
   wrongly combined when interpolations were adjacent, since empty
   string parts were not added reliably.

-  **Python 3.14+:** Fix, ``__annotate__`` functions now have frames,
   since they can use closure variables and must be able to raise
   errors.

-  **Python 3.14+:** Fix, objects that are already immortal had their
   reference counter modified by the static immortal handling, degrading
   them from static immortals to plain immortals and changing e.g.
   ``sys.getrefcount`` values, which is now avoided.

-  **Python 3.14+:** Fix, the compiled types used the CPython generic
   attribute and allocation functions directly, which debug mode on
   Windows rejects, they are now set up by ``Nuitka_PyType_Ready`` from
   indicators instead.

-  **Python 3.15:** Fix, the ``_math_integer`` extension module was
   missing from the standard library modules known to never raise on
   import, which prevented optimizing its imports.

-  **Python 3.15:** Fix, the ``Py_GetPath`` API was no longer available,
   requiring an explicit declaration again.

-  **Python 3.15:** Fix, the older inline copy of Scons no longer works
   there, now all Python 3.7+ versions use the newer copy that was
   previously only used on Windows.

-  **Python 3.15:** Fix, creating ``long`` objects triggered assertions
   there, since the tag field needs initialization before setting the
   sign and digit count.

-  **Python 3.15:** Fix, the layout of type variable objects gained a
   ``qualname`` field that needs to be filled in from the code object of
   the function that computes the value.

-  **Standalone:** Fix, the source package ``__init__.py`` is now
   preferred over a C extension ``__init__.so`` or ``__init__.pyd``
   file, respecting the recompile decisions of the user, whose plugin
   queries are now also cached.

-  **Standalone:** Fix, packages with both source and extension module
   files gave duplicate module entries when included by the user, now
   the recompile decision decides the preferred one, like it already did
   for package ``__init__`` files.

-  **Standalone:** Fix, included symlinks whose target was not yet
   copied were dereferenced, now they are copied after the files, so
   their targets are present and the links can be preserved.

-  **Standalone:** Fix, DLLs used by ``openvino`` and ``av`` were
   duplicated when they were already included through their package, and
   could then be found instead of the package directory one, where
   OpenVINO discovers its frontends and plugins, and versioned shared
   libraries like ``libopenvino.so.2503`` are no longer included from
   data file directories.

-  **Standalone:** Fix, shared libraries next to the main script or in
   directories added with ``global-sys-path`` were dropped when reducing
   the used DLLs, now these program directories are considered part of
   the search path and kept.

-  **Reports:** Fix, plugin report data was silently discarded, since
   the report generation did not use the key/value pairs and swallowed
   all errors, it is now included and validated.

-  **Plugins:** Fix, plugins that put files into the build directory
   could not do that after other processing, as the directory was
   removed before the final result callback, which is now called first.

-  **Windows:** Fix, the experimental MinGW64 usage with Python 3.13 and
   higher did not work in Python debug mode, as the internal structure
   offsets for debug builds were missing.

-  **Windows:** Fix, NTFS junctions were not resolved before the drive
   letter check when testing if a filename is inside a path, so e.g.
   relative report paths could escape their prefix.

-  **Windows:** Fix, the increased stack size was not applied to onefile
   DLL mode, as it was only done in EXE mode.

-  **Windows:** Fix, some non-ASCII DBCS paths cannot be handled by
   Dependency Walker, which would then not find dependencies in them,
   and the ``pefile`` based tool is now used for affected binaries
   instead, with a warning given once.

-  **MSYS2:** Fix, normalized paths were missing in plugin and DLL
   handling, e.g. for the ``pywin32`` system directory and ``glfw``
   library paths.

-  **macOS:** Fix, code signing no longer mutates the keychain file,
   since the ``security`` commands change it in place, a temporary copy
   is now used instead.

-  **macOS:** Fix, the architecture prefix is now also applied to
   ``git`` and other tool invocations in the process execution helpers,
   since these only exist as ARM64 binaries in newer Xcode versions,
   which broke e.g. the test tooling in translated ``x86_64`` processes.

-  **macOS:** Fix, debugging translated ``x86_64`` binaries on Rosetta
   did not work, since the ``lldb`` shim of newer Xcode is ARM64 only,
   now getting the ``arch`` prefix, and the debug server requires the
   binary to allow being debugged, so accelerated mode with a
   ``--debugger`` is now signed with the entitlements that standalone
   mode already uses.

-  **Compatibility:** Fix, nested frames used the same exception line
   number storage, leading to corruption of either the inner or outer
   line numbers in exceptions, they now have separate storage.

-  **Compatibility:** Fix, values used in ``and`` and ``or`` expressions
   could lose their escape tracking, so e.g. adding to a set through
   them could corrupt values, they now handle their operands like the
   conditional expressions do.

-  **PGO:** Fix, the ``isolated`` Python flag did not work with Python
   PGO mode, since its input build is accelerated and loads the standard
   library from ``sys.path``, for which the isolation is now skipped,
   while accelerated mode now rejects the flag with an error, as Nuitka
   empties ``sys.path`` there.

-  **Scons:** Fix, the linker response file workaround for command line
   length limits was only used for GCC mode, so linking could fail with
   many modules for Clang and Zig modes, which now benefit from it as
   well.

-  **Scons:** Fix, the target of the build is now always created as
   ``_nuitka_temp`` with the proper extension in the build directory and
   renamed into place after the build, avoiding paths that the C
   compiler cannot encode, e.g. for Unicode output binary filenames.

-  **Scons:** Fix, the stack size limit of the scons process is now
   raised on non-Windows, so compiling very large generated source files
   cannot crash the C compiler child processes with a stack overflow.

-  **Distutils:** Fix, the project expected data files check reported
   files like ``py.typed`` that Nuitka ignores by default as missing,
   and treated user included extra data files as a mismatch, now only
   actually missing files are an error.

-  **Distutils:** Fix, generated main entry point files in the source
   directory could shadow the modules they import for project name based
   builds, since that directory was only ignored for output folder based
   builds before.

-  **Watch:** Fix, the pipenv lock file of a case was looked up in the
   case directory rather than the result path, giving wrong paths on
   updates.

-  **AIX:** Fix, COFF dump based dependency detection for archives now
   extracts object members to a temporary file before dumping them,
   since the direct member selection was not portable.

-  **AIX:** Fix, the Python DLL is now properly detected, so it no
   longer needs to be added as a data file, which was conflicting with
   the DLL.

-  **Scons:** Large data blobs on ``x86_64`` Linux now use the medium
   code model and large data sections for the ``incbin`` and ``linker``
   resource modes, so blobs beyond the 2 GB range of the small code
   model no longer give relocation errors.

Package Support
===============

-  **Standalone:** Added support for newer ``PyAV``. (Added in 4.2.1
   already.)

-  **Standalone:** Fix, ``vtk8`` was no longer working, since the
   package path configuration was needlessly restricted to ``vtk``
   version 9 and higher. (Fixed in 4.2.1 already.)

-  **Standalone:** Added support for the latest ``toga`` on macOS, with
   the ``toga_cocoa.resources`` dependency now included. (Added in 4.2.1
   already.)

-  **Standalone:** Added support for Tkinter version 9.1.

-  **Standalone:** Added support for the ``onnxruntime`` DLLs on
   non-Windows.

-  **Standalone:** Added ``gevent.selectors`` to the implicit imports of
   ``gevent``.

-  **Standalone:** Added lazy loader support for newer
   ``huggingface_hub``, covering the ``huggingface_hub.utils`` module
   with its class based lazy module.

-  **Standalone:** Added support for the ``wirerope`` package, working
   around compiled function type checks using anti-bloat replacements.

-  **Standalone:** Fix, the ``imgui_bundle`` GLFW backend used a
   different GLFW library than the ``glfw`` package, and three copies of
   it were included, now the one needed library is shared by both.

-  **Plugins:** Fix, the ``PySide6`` ``singleShot`` timer workaround
   protected the wrong argument when called with more arguments,
   allowing the issue it is meant to avoid to occur. (Fixed in 4.2.1
   already.)

-  **Plugins:** Made ``PySide6`` work in module mode using configuration
   references.

-  **Plugins:** Added support for ``gi.repository`` namespaces, using
   virtual modules that resolve them at run time and include their
   typelib dependencies, replacing the previous inclusion of all typelib
   files.

-  **Plugins:** Added support for newer versions of the ``lazy_loader``
   package, using its ``attach_stub`` interface rather than the private
   stub visitor.

-  **Plugins:** Fix, compiled methods in ``PySide6`` signal slots failed
   with a ``SystemError`` on Shiboken builds using the unlimited API,
   e.g. conda-forge, which call ``PyFunction_GetDefaults``, with cached
   wrappers now used when a probe detects this issue.

-  **Plugins:** Fix, the ``torch`` config module detection only matched
   exact ``config`` and ``_config`` names, missing modules like
   ``torch._inductor.config_comms``, whose ``_compile_ignored_keys``
   were then left unhandled.

-  **Plugins:** Fix, the ``torch.jit`` plugin missed ``script_method``
   uses, and ``script`` or ``script_method`` used as decorators without
   a call, so modules using these forms were not handled.

-  **Plugins:** The ``source-inclusion`` plugin now records source files
   by intercepting ``linecache.getlines`` during the probe run, so that
   ``inspect.getsource``, ``inspect.getsourcelines``, and
   ``inspect.findsource`` all work, its probe timeout defaults to no
   timeout, and plugin cache contribution values no longer need to
   include the plugin name.

New Features
============

-  **Python 3.15:** Pronounce Python 3.15 as experimentally supported.

-  **Python 3.13:** Added a compatible frames locals proxy
   implementation, with frame locals of compiled functions now held in a
   C struct that the frame can point at, and available for all scopes
   with ``--experimental=force-locals-frame-proxy``, where the proxy is
   a write-through mapping, but coming with a performance penalty. We
   want to only selectively enable that for functions known to need it
   in future releases.

-  **Python 3.14:** Added source generation for function calls and more
   hard import types for ``__annotate__`` functions. (Added in 4.2.1
   already.)

-  **Python 3.14:** Added source generation for more constant value
   types for ``__annotate__`` functions, e.g. ``bytes``, ``range``,
   ``slice``, ``bytearray``, and ``complex`` values, including
   non-finite components. (Added in 4.2.1 already.)

-  **Python 3.14:** Added support for closure variables in
   ``__annotate__`` functions, which no longer need to fall back to
   compiled C code, with the providing functions using real Python cell
   objects rather than compiled cells, as ``annotationlib`` requires for
   re-wrapping them.

-  **Python 3.14:** Added source generation for many more constructs of
   ``__annotate__`` functions, e.g. all binary operators, set displays,
   template strings, the ``abs`` and ``repr`` unary operations,
   ``type(x)`` calls, built-in references including anonymous ones like
   ``NoneType`` or ``function``, and ``ctypes.CDLL``.

-  **Python 3.15:** Added support for the new ``frozendict`` type as a
   constant, including optimization of its constant values, where deep
   copies are only made when nested values can still change.

-  Package configuration can now reference other configurations with
   ``include-config``, and configure the main module through the
   ``<main>`` pseudo name.

-  **Plugins:** Added support for virtual modules, i.e. modules that
   plugins provide generated source code for, used for modules that only
   exist at run time, and that can also be included on the command line.

-  **PGO:** The class dictionary shape of ``__prepare__`` call results
   is now detected and captured, allowing classes with a plain
   dictionary namespace to benefit from optimizations, with mismatches
   ignored by default, raising a ``RuntimeError`` when the
   ``pgo-assertions`` non-deployment flag is active, and aborting in
   debug mode.

-  **UI:** Added the ``__uncompiled__`` module value for modules
   provided as bytecode, with the same information as ``__compiled__``,
   so ``globals().get("__uncompiled__", globals().get("__compiled__"))``
   tells whether Nuitka provided a module, whether compiled or as
   bytecode, and the new ``python_runtime_dir`` and ``process_exe``
   fields of ``__compiled__`` replace the deprecated
   ``__nuitka_binary_dir`` and ``__nuitka_binary_exe`` variables.

-  **Plugins:** Implicit imports can now have a reason provided by the
   plugin, and compilation reports include implicit module usages with
   it, making it easier to see where and why a module was added.

-  **Windows:** Added age based cleanup for ``clcache``, removing cache
   entries not modified for a while, controlled by the
   ``NUITKA_CLCACHE_MAX_AGE_DAYS`` environment variable, defaulting to
   30 days, with a value of 0 disabling it, and performed at most every
   ``NUITKA_CLCACHE_CLEANUP_INTERVAL_DAYS`` days, defaulting to 7,
   replacing the previous maximum size based full cleanup.

-  **Plugins:** Added support for redacting option values, so plugins
   can mark their sensitive options, and compilation reports and the
   logged command line show them as "REDACTED" instead.

-  **UI:** Added support for disabling the onefile splash screen at
   runtime, by setting the ``NUITKA_SPLASH_SCREEN`` environment variable
   to ``0`` or ``off``, e.g. for automated tests, with the application
   side dismissal of the splash screen still working.

-  **AIX:** Added the ``xcoff_obj`` resource mode, generating XCOFF64
   object files with the constants blob directly instead of C source
   arrays, which avoids the size limits of the ``code`` mode, and can be
   selected with the ``NUITKA_RESOURCE_MODE`` environment variable.

-  **UI:** Made the ``--main-entry-point`` option usable without
   ``--project``, requiring a project name for the output naming and
   making sure the entry point module is included.

-  **Plugins:** Package configuration merging now works for all
   sections, extending lists and updating mappings, so user
   configurations can extend the standard configuration of a module,
   with only mismatching entry types giving an error that names the
   module and section.

Optimization
============

-  **Standalone:** Moved implicit import consideration from module
   recursion into the optimization pass, avoiding an unnecessary third
   pass for standard library modules using a cold bytecode cache. (Added
   in 4.2.2 already.)

-  **Standalone:** Enabled LTO for the "Python Build Standalone" flavor
   as well, since it is known to be supported. (Added in 4.2.2 already.)

-  **Standalone:** The import lowering to fixed and hard imports now
   also handles the ``fromlist`` submodule imports that ``__import__``
   performs, so those apply there correctly.

-  Unpacking from values that are known to be indexable now uses direct
   subscript access instead of the iterator protocol, making e.g. ``a, b
   = some_tuple`` a lot faster, with starred unpacking to follow once
   this has proven stable.

-  Loop value traces now detect identity stability of values, enabling
   more optimizations, and when the loop analysis gives up, the continue
   traces are now reversed properly, which could otherwise produce false
   results.

-  Slice values built from constants are now cached, except when they
   contain mutable values, which are still created at runtime to avoid
   corruption.

-  Internal source code references are now actually used again, which
   was lost in a memory saving refactor years ago, lowering the
   generated code amount for some constructs.

-  Replaced runtime assertions with static assertions where possible,
   using a shared ``STATIC_ASSERT`` helper.

-  The meta path loader entries now reference their pre-load, post-load,
   and parent entries directly rather than relying on name based
   lookups, with the main module now determined by a flag rather than
   its name.

-  Avoided passing the frozen module count as a C define, since that
   could break caching, using an accessor function instead.

-  Module and class code objects are now specialized with fixed details,
   saving constant blob space, and the module code object name is now
   always ``<module>``, which actual upstream code relies on to identify
   module frames.

-  Generator expression code objects are now specialized, since they
   lack attributes of functions, saving space and sharing the
   ``<genexpr>`` name.

-  Direct CPython C-API calls were replaced with Nuitka helper
   replacements where they exist, e.g. ``LOOKUP_ATTRIBUTE`` and
   ``SET_SUBSCRIPT``, which is mostly a cleanup, but relevant for the
   locals dictionary handling at startup.

-  Binary operations of compile time constants are now folded during
   tree building already, avoiding optimization churn and giving
   compatible ``match`` behavior, e.g. for folded complex literals.

-  Compile time constant folding now uses the same limits as CPython for
   too large results, e.g. 128 bit integers for multiplication, 256
   items for collections, and 4096 characters for strings.

-  **macOS:** The Homebrew rpath scan is now limited to directories that
   hold libraries, pruning include, docs and other trees, which
   previously registered tens of thousands of paths on every standalone
   build.

-  Package configuration parsing now prefers the C based ``CSafeLoader``
   of a libyaml built PyYAML when available, and caches the ordered
   loader class, making it several times faster on the large
   configuration file.

-  The ``try``/``else`` construct no longer uses an indicator variable
   when the handling aborts, since only normal completion of the ``try``
   block can reach the ``else`` block then.

-  Loop traces that are not used no longer mark late attached continue
   traces as used, which could prevent dead assignment removal.

-  The generated ``getVisitableNodes`` implementations now use tuple
   literals and concatenation instead of building and converting lists,
   which speeds up tree visits for many node types.

-  Added more C float helper variants for comparisons and binary
   operations, e.g. ``RICH_COMPARE_LE_CFLOAT_CFLOAT`` and
   ``BINARY_OPERATION_ADD_CFLOAT_FLOAT``, fixing missing overloads, they
   are groundwork for intermediate value type selection and not used
   yet.

-  Direct imports were added, where modules are imported through their
   loader entry with a shared load state under the module lock of the
   import machinery, so that pre- and post-load trigger modules are
   directly linked, and a module is run only once regardless of the load
   path.

-  Built-ins like ``open``, ``print``, ``sorted``, ``reversed``,
   ``enumerate``, ``zip``, and ``memoryview`` now have specs and
   generated nodes, going through the hard import node machinery,
   replacing the manually written ``open`` nodes.

-  Incomplete loop variables are now resolved in the same optimization
   pass that discovered them, avoiding an unnecessary extra full pass.

-  ``visitTree`` now uses an iterative traversal rather than recursion,
   which saves a large part of the time spent on the visiting mechanics
   and speeds up the optimizations overall.

-  The ``io.open`` built-in is now treated like ``open``.

-  **OpenBSD:** Added support for getting the binary path on OpenBSD 8
   using the ``getexecpath`` function intended for that.

Anti-Bloat
==========

-  Avoided using ``pydoc`` in the official ``PySimpleGUI`` package as
   well, which so far was only done for the non-official one. (Fixed in
   4.2.1 already.)

Organizational
==============

-  **UI:** Made the ``--file-description`` help text clear that it is no
   longer Windows only, as it is also used as the summary of the
   AppStream metadata of Linux ``--mode=app`` mode. (Fixed in 4.2.1
   already.)

-  **Release:** Added ``clangd`` to the CI container to allow checking
   with it. (Added in 4.2.2 already.)

-  **Release:** Made it clear that on Python 3.14 and higher, the
   standard library ``compression.zstd`` is used instead of the
   ``zstandard`` package in the requirements.

-  **AI:** Added the ``setup-pr-branch`` skill for setting up fork pull
   request branches for pushing updates, pointed the
   ``module-not-found`` skill at the MRE workflow, and ignored the
   scratch folder used for AI work.

-  **Docs:** Made it clear in the Developer Manual that Python 3.14 is
   covered by feature parity.

-  **Docs:** Integrated the website documentation changes into the User
   Manual, including the report template data tables and the CPU
   architecture baseline section.

-  **Quality:** Disabled more ``ruff`` warnings that are not important
   for Nuitka, and enhanced the ``clangd`` and Visual Code configuration
   for correctness.

-  **UI:** The error message for ``--static-libpython=yes`` with the
   "Python Build Standalone" flavor now includes a hint for downloading
   the full build that supports it.

-  **Quality:** Made the check for unpushed files work for branches
   without a remote, comparing against the merge base or default branch
   instead.

-  **Docs:** Removed the Doxygen based API documentation generation and
   its tooling, as it never reached a usable state and is not used
   anymore.

-  **Scons:** Slow C compilation reports now name the C file that caused
   them, making it easier to identify scalability problems.

-  **Quality:** The private pip space is now usable with multiple
   ``site-packages`` layouts, e.g. from different Python installations
   of it, considering all of them instead of refusing.

-  **UI:** Added the ``--pgo-json`` option to write the PGO input file
   contents as JSON for debugging and testing, and the
   ``--devel-pgo-warn-unknown`` option to report PGO values that are not
   usable.

-  **AI:** The verification rules now hint at using the WSL host Python
   installations through ``/mnt/c``.

-  **Debian:** The package builder image script now uses archive URLs
   for old Debian and Ubuntu releases, trusts the expired ``jessie``
   archive key explicitly, and includes ``aptitude`` and
   ``build-essential`` needed for the dependency resolution of pbuilder.

-  **Quality:** The pre-push hook now allows downloads for the
   ``pylint`` checks, like the formatting checks already do.

-  **Quality:** Tools of the private pip space that cannot be executed
   at all are quietly treated as not existing, so that a broken binary
   no longer stops their download.

-  **UI:** The anti-bloat plugin option help no longer advertises the
   ``nofollow`` choice, which was only available as a regular user
   command line option since last release.

-  **Scons:** ccache files are now stored in a directory per Python ABI
   version, so that cache cleanup does not interfere between versions.

-  **Quality:** The git patching now tolerates files that are staged but
   already deleted from the working tree, instead of crashing.

-  **Quality:** The BOM transfer of the auto-format tool no longer
   crashes for new files, reading the source contents once and only
   updating the target file when the BOM changes.

-  **Quality:** The auto-format tool now replaces all forms of
   typographic dashes and hyphens in text files and Python comments with
   plain dashes.

-  **Coverage:** Publishing coverage data now copies the files into the
   coverage directory directly, since the CI does the uploading, instead
   of the previous ``scp`` transfer.

-  **Debugging:** Added the ``keep-dependency-walker-files``
   experimental option, which keeps the output and configuration files
   of the Dependency Walker on Windows for inspection instead of
   deleting them.

-  **UI:** On non-glibc Linux, e.g. musl based systems, importing
   extension modules from a statically linked binary, e.g. with
   ``-static``, now gives a ``RuntimeError`` explaining that dynamic
   loading is not supported, instead of the low level "Dynamic loading
   not supported" error, and this can be disabled with
   ``--no-deployment-flag=static-extension-loading``.

-  **Watch:** Added the ``--accept-pypi-bumps`` option, which accepts
   version bumps of existing packages in ``Pipfile.lock`` files and
   related report changes for PyPI updates, while newly added or removed
   packages remain in the diff for review.

-  **Debugging:** Added the ``--debug-address-sanitizer`` option to
   compile and link with AddressSanitizer instrumentation, known to work
   with GCC and Clang, and implying debug information, with leak
   detection disabled by default for the compiled program, since Python
   and third party libraries intend to leak, and it can be enabled with
   ``ASAN_OPTIONS=detect_leaks=1``.

-  **Quality:** Suppressed or solved more warnings for the ``clangd``
   LSP, e.g. unused includes and internal undefined references in C
   code.

Tests
=====

-  Added support for the ``win32``, ``linux``, and ``macos`` variables
   in ``wait_for`` conditions of ``nuitka-watch`` test cases. (Added in
   4.2.1 already.)

-  Added ``--devel-no-bytecode-to-compiled-fallback`` to
   ``nuitka-watch`` compilations with Python 3.14 and higher, requiring
   that annotate functions do not fall back to compiled code for the
   packages we actively monitor.

-  The test runner now displays the full Python version string, which is
   useful for release candidate versions, where the numeric version
   alone is ambiguous.

-  Allowed to specify test names without their version specific suffixes
   in the test runner.

-  Enhanced the XML comparison utility to run Nuitka with
   ``--generate-c-only`` and ``--nofollow-imports``, comparing the XML
   output files directly.

-  Fixed the ``BrotliUsing`` and ``PmwUsing`` tests to specify
   standalone mode, so they become usable of their own.

-  Avoided specifying default file reference choices in the CPython
   comparison tool, where they only cause warnings.

-  The test runner now supports the ``_3.py`` suffix for tests that
   require Python 3 at minimum, replacing the previous ``32`` suffix
   that was used for those.

-  The test runners now support ``--pattern`` filters and a ``--skip``
   option that implies resuming, with the ``only``, ``resume``,
   ``skip``, ``search``, ``coverage``, and ``all`` shortcuts adjusted,
   and partial runs no longer update or delete the resume state.

-  The output comparison tool now normalizes temporary file names of
   Windows error messages as well, like it already did for POSIX
   ``/tmp`` paths.

Cleanups
========

-  The temporary filename context manager now deletes the file itself,
   also on errors, simplifying its users such that don't have to do it.
   (Fixed in 4.2.1 already.)

-  **Quality:** Addressed the warnings reported by the ``clangd`` LSP,
   adding shared headers for the long digit, dictionary internal, power,
   and repeat helpers, and organizing the IDE only includes.

-  **Quality:** Updated the inline copy of ``hedley`` to the latest
   version, and added the dump backtraces declaration for the ``clangd``
   LSP.

-  Generalized the deferred release handling in code generation, now
   allowing values to be released at the end of their code scope when
   needed.

-  **Debugging:** Fixed that disabling all free lists was not fully
   effective, since the release path still used them.

-  Unbound local and closure errors are now formatted by helpers from
   the frame's code object, removing the per-raise-point variable name
   constants and inline exception chaining.

-  Removed dead code for generator expression frames that was no longer
   used.

-  Removed the ``--experimental=old-code-objects`` support, as the
   constants blob based code objects are the only mechanism now.

-  De-duplicated the ``MODLIBS`` entries used for linking.

-  Node classes can now use comma separated conditions, e.g. ranges, in
   their ``python_version_spec`` declaration.

-  The meta path loader now uses the ``OS_LISTDIR`` helper instead of
   its own duplicate of the ``os.listdir`` wrapping.

-  **Debugging:** Removed an invalid assertion when throwing into an
   async generator, since the ownership was transferred and the
   exception state could already be released.

-  Removed dead code and unused slots, e.g. for closure variable
   demotion, generator return checks, and trace collection variable
   versions.

Summary
=======

This release pronounces Python 3.15 as experimentally supported, with
its new ``frozendict`` type handled as a constant, and adds a compatible
frame locals proxy implementation for Python 3.13, which is experimental
for now and intended to be selectively enabled for the functions that
need it in a future release.

The Python source generation for ``__annotate__`` functions no longer
falls back to compiled code for closures, and now covers many more
constant value types and constructs.

Optimization work continues with unpacking from known indexable values
using direct subscript access instead of the iterator protocol, making
e.g. ``a, b = some_tuple`` a lot faster, with starred unpacking to
follow once this has proven stable. Built-ins like ``open``, ``print``,
``sorted``, ``reversed``, ``enumerate``, ``zip``, and ``memoryview`` now
have specs and generated nodes, going through the hard import node
machinery, and compile time constant folding now uses the same limits as
CPython.

The ``except*`` support of Python 3.11 and higher is now complete and
usable, matching CPython by matching each handler against the remaining
exception group in sequence, publishing the match as the current
exception, and collecting exceptions raised by handlers.

Package support improved for ``gi.repository`` namespaces through
virtual modules, ``PySide6`` signal slots and module mode, ``toga`` on
macOS, and Tkinter version 9.1, among others.

All in all, Nuitka development continues at a steady pace and even more
optimization has been prepared for the next release.

********************
 Nuitka Release 4.2
********************

This release adds many new features and corrections with a focus on
Python 3.14 official support, new installers for Windows and Linux
(macOS already had one), and initial, experimental support for Python
3.15.

Bug Fixes
=========

-  **Python3:** Fix, nested generators did not make the exception being
   handled in the delegating generator visible to the code they delegate
   to, so ``sys.exc_info()`` gave wrong results there. (Fixed in 4.1.1
   already.)

   .. code:: python

      import sys


      def inner():
          print(sys.exc_info()[0])  # 4.1: None (bug), 4.1.1: KeyError (correct)
          yield 1


      def outer():
          try:
              raise KeyError("caught")
          except KeyError:
              yield from inner()


      next(outer())

-  **Python 3.10+:** Fix, compiled coroutines left the result of their
   send slot uninitialized when they finished by raising, so callers
   like ``asyncio`` could observe garbage values. (Fixed in 4.1.1
   already.)

-  **Python 3.14:** Fix, debug builds in module mode needed handling for
   the reference tracing runtime access, and adapted headers are no
   longer used for MSVC, where the compiler and runtime layouts match.
   (Fixed in 4.1.1 already.)

-  **Python 3.11/3.12:** Fix, optimized class calls bypassing
   ``object_new`` did not initialize the managed dict inline values, so
   the first attribute assignment fell back to a separately allocated
   dictionary, which was non-optimal and caused incompatibility in
   corner cases. (Fixed in 4.1.2 already.)

-  **Python 3.11+:** Fix, compiled frame locals were not stored in the
   interpreter frame ``localsplus`` slots, making them invisible to
   CPython frame introspection. (Fixed in 4.1.2 already.)

-  **Python 3.12+:** Fix, the ``__type_params__`` attribute of generic
   functions was always empty. (Fixed in 4.1.2 already.)

-  **Python 3.14:** Fix, frame locals were cleared too late in the
   deallocator, after the code object and extra locals were already
   released, which could cause crashes. (Fixed in 4.1.2 already.)

-  **Python 3.14:** Fix, type complaint exception messages now use the
   ``__qualname__`` of the offending type, as CPython does. (Fixed in
   4.1.2 already.)

-  **Python 3.14:** Fix, the ``ctypes`` dependency configuration did not
   work in flavors where ``_ctypes`` is a built-in module rather than an
   extension module. (Fixed in 4.1.3 already.)

-  **Python 3.12+:** Fix, the ``has_builtin_module`` helper of Nuitka
   package configuration did not return a boolean value, which could
   break conditional configuration. (Fixed in 4.1.3 already.)

-  **Standalone:** Fix, standard library path detection for the "Python
   Build Standalone" flavor now considers symlinks in directory
   components. (Fixed in 4.1.2 already.)

-  **Plugins:** Fix, ``mypyc`` runtime detection didn't happen for
   submodules of a package, which affected at least the ``chardet``
   module. (Fixed in 4.1.1 already.)

-  **Windows:** Enables UTF-8 mode for attached consoles, since
   otherwise the CRT runtime could hang or corrupt outputs and inputs.
   (Fixed in 4.1.1 already.)

-  **Windows:** Fix, ``multiprocessing`` was not fully working in
   onefile DLL mode, since spawning needs to point to the outer binary,
   not the DLL. (Fixed in 4.1.1 already.)

-  **Windows:** Fix, memory issue for 32 bit Python onefile compression,
   where parallel zstandard compression ran into memory issues for even
   small files when using multiple threads. (Fixed in 4.1.1 already.)

-  **Windows:** Fix, console attaching did not work for onefile DLL mode
   with runtime DLLs included, since the DLL uses a separate CRT
   instance with uninitialized stdio streams, so Python level output and
   input were not working. (Fixed in 4.1.3 already.)

-  **Windows:** Fix, relative paths for the onefile temp directory
   specification did not work in onefile DLL mode. (Fixed in 4.1.3
   already.)

-  **Windows:** Fix, DLL dependency scanning failed when it encountered
   folders without read permission, these are now ignored. (Fixed in
   4.1.3 already.)

-  **macOS:** Fix, header padding is now also possible for
   ``--mode=dll``, since otherwise ``install_name_tool`` cannot rewrite
   the load paths of the output. (Fixed in 4.1.1 already.)

-  **macOS:** Fix, existing signatures of frameworks were no longer
   copied, as they became invalid after relocation and broke re-signing
   of the binaries. (Fixed in 4.1.1 already.)

-  **macOS:** Fix, now handles another form of self dependency from
   absolute paths. (Fixed in 4.1.1 already.)

-  **macOS:** Fix, detection of statically linked libraries did not
   work, since the ``file`` command output was not used yet, so they
   were treated like dynamic ones, leading to errors. (Fixed in 4.1.2
   already.)

-  **macOS:** Fix, now detects another variation of self dependencies,
   where a less-versioned binary depends on its more versioned self.
   (Fixed in 4.1.2 already.)

-  **Debian:** Fix, ``--disable-ccache`` did not work when the compiler
   binary was a symlink, e.g. from the Debian ``ccache`` package. (Fixed
   in 4.1.2 already.)

-  **Linux:** Fix, large constant blobs could cause linker errors on the
   ``x86_64`` architecture, since the default small code model limits
   code and data to 2GB, now the medium code model is used in that case.
   (Fixed in 4.1.3 already.)

-  **AIX:** Fix, potential memory leak in the ``dladdr`` helper. (Fixed
   in 4.1.3 already.)

-  Fix, no longer depended on ``os.__file__`` for detecting the standard
   library path, since that is not a usable path when Nuitka itself is
   compiled in accelerated mode, now ``types.__file__`` is used instead.

-  Fix, trimming the ``importlib`` bootstrap frames off the traceback on
   error exit now handles missing tracebacks, since very early failures
   can have no traceback at all.

-  Fix, when creating generator, coroutine, and asyncgen objects, the
   assignment of closure variables was not checked for exceptions, so
   such assignments could be wrongly optimized away.

   .. code:: python

      def make(flag):
          if flag:
              raise ValueError

          x = 1

          def gen():
              yield x  # x is a closure variable

          return gen()

      make(True)  # must raise ValueError here

-  Fix, when running a package main module with ``--python-flag=-m``,
   the ``__spec__`` value was ``None``, breaking code that uses it, e.g.
   ``importlib.resources.files()``, now a proper ``ModuleSpec`` is set.

   .. code:: python

      # package_main/__main__.py
      import importlib.resources

      # Running as "python -m package_main", this needs __spec__.
      print(importlib.resources.files("package_main"))

-  Fix, for fixed import modules, accessing a missing import name used
   the attribute lookup and raised ``AttributeError``, now it raises
   ``ImportError`` as CPython does.

-  Fix, fixed imports that failed at runtime could segfault, now the
   failure is handled properly.

-  Fix, the hard import modules ``site``, ``pkg_resources``, and
   ``importlib_resources`` are now treated as possibly raising, since
   they can be broken in broken installs.

-  Fix, file listing no longer crashes on case-insensitive filesystems
   when a directory that needs to be ignored differs in actual case.

-  Fix, the optimization was not fully deterministic, since iterating
   over the set of escapable variables had unstable ordering, causing
   behavior differences between otherwise identical builds.

-  Fix, decoding of localized filenames only copied the bytes, so
   multi-byte characters in paths were not decoded at all. On Linux the
   environment locale is now respected with a UTF-8 fallback, and
   FreeBSD and NetBSD use the macOS UTF-8 handling.

-  **Python 2:** Fix, when Nuitka itself was compiled by Nuitka,
   executing Scons could race on the import lock, since
   ``subprocess.Popen(close_fds=True)`` imports the ``resource`` module
   late, which is now pre-loaded.

-  **Python 2.6:** Fix, ``re.sub(flags=...)`` does not work there, now a
   wrapper is used when flags argument is needed.

-  **Python 3.5:** Fix, now uses ``PyImport_CreateModuleFromInitfunc``
   for the meta path loader.

-  **Python 3.7+:** Fix, the outermost iterator of an async
   comprehension was wrongly awaited, since whether the qualifier is
   async was not checked before wrapping, causing a ``TypeError`` at
   runtime.

   .. code:: python

      import asyncio

      async def source():
          yield 1
          yield 2

      async def main():
          # The outermost iterator of an async comprehension must be
          # a plain iterable, it must not be awaited.
          return [i for x in [1] async for i in source()]

      print(asyncio.run(main()))  # [1, 2], not TypeError

-  **Python 3.8+:** Fix, when ``anext()`` or ``aclose()`` failed with
   "asynchronous generator is already running", the ``asend`` and
   ``athrow`` wrappers were left unclosed, so using them again could
   misbehave.

-  **Python 3.9+:** Fix, generic aliases did not release their values
   when being released, now they do.

-  **Python 3.11+:** Fix, a ``__class_getitem__`` set to ``None`` or a
   non-callable now makes the type non-subscriptable with ``TypeError``
   correctly.

-  **Python 3.12.4+:** Fix, throwing an exception into the ``asend`` or
   ``athrow`` wrappers of an already running async generator was not
   rejected, which could run the generator body concurrently.

-  **Python 3.13+:** Fix, was rejecting clearing of suspended frames in
   general, now only generator-owned suspended frames are rejected, as
   CPython does.

-  **Python 3.13+:** Fix, when adapting header files, an assertion in
   ``pycore_long.h`` referenced a stripped macro, causing link errors in
   debug builds.

-  **Python 3.14:** Fix, now follows the CPython changes in
   ``async``/``await`` error messages and the ``with`` statement
   attribute lookup order.

-  **Python 3.14:** Fix, reference count leaked the ``__annotate__``
   functions, now they are properly released.

-  **Python 3.14.7+:** Fix, the error message for source files with
   encoding issues matches CPython 3.14.7 changes, where the byte
   position is reported relative to the seek point after the encoding
   declaration.

-  **Python 3.15:** Fix, follow ``__cached__`` module attribute removal.

-  **Python 3.15:** Fix, follow the ``TypeVarTuple`` object changes.

-  **Python 3.15:** Fix, follow the changes in duplicate parameter and
   encoding error messages.

-  **Python 3.15:** Fix, follow the complex call argument error message
   changes.

-  **Python 3.15:** Fix, the ``_math_integer`` extension module reports
   its ``__name__`` wrongly as ``math.integer``, which is now worked
   around as well.

-  **Compatibility:** Fix, the ``__builtins__`` value of compiled
   functions is not always a module, but can already be a dict, e.g. for
   functions created with ``exec``, so accessing ``__builtins__`` failed
   in those cases.

   .. code:: python

      import builtins

      namespace = {"__builtins__": vars(builtins)}

      exec(
          """
      def f():
          return 42
      """,
          namespace,
      )

      f = namespace["f"]
      print(f.__builtins__ is vars(builtins))  # must be True

-  **Plugins:** Fix, permission errors during DLL and data file scans
   now give a clear error message pointing at the unreadable directory
   and its likely cause, instead of crashing outright.

-  **Plugins:** Fix, ``replacements_re`` were not really working newline
   neutral.

-  **Plugins:** Fix, now splits comma-separated
   ``--noinclude-qt-plugins`` just like ``--include-qt-plugins``.

-  **Windows:** Fix, the length check for generated C source filenames
   only considered the basename, so long build directory paths could
   exceed the path length limit, now the full path is budgeted and a
   hashed name is used when needed.

-  **Windows:** Fix, removing an environment variable during startup did
   not clear the underlying process environment, so unset variables
   could still be visible to child processes, causing issues with PGO at
   times.

-  **Windows:** Fix, prevented a file handle leak in the pefile-based
   DLL dependency detection, which is used for ARM64 or with
   ``--experimental=force-dependencies-pefile``, since the PE file was
   not closed after use.

-  **MSYS2:** Fix, DLL configuration paths were not normalized, which
   turned them into illegal paths errors during compilation.

-  **macOS:** Fix, now checks for the ``create-dmg`` tool availability
   early during options processing.

-  **macOS:** Fix, dependency scans no longer run into permission
   issues.

-  **macOS:** Fix, no longer crashes at runtime on Chinese app names.

-  **macOS:** Fix, now unlocks the keychain more robustly for CI and ssh
   contexts.

-  **Linux:** Fix, onefile mode now links ``pthread`` explicitly, which
   older Linux versions require, since there ``pthread`` is not yet part
   of ``libc``.

-  **Distutils:** Fix, for ``--project`` the ``tool.nuitka`` options
   were not used.

-  **Distutils:** Fix, using ``--project`` with a project that has no
   name set now gives a clear error message telling where to set it,
   instead of failing later in confusing ways.

-  **Distutils:** Fix, the entry point options now pass the project name
   through, so ``--main-entry-point`` builds derive their output name
   from the project, and the misnamed ``--project-requires`` option was
   renamed.

-  **PGO:** Fix, the Python PGO output is now initialized before the
   meta path loader, since probes during loader setup otherwise wrote to
   an uninitialized file handle and crashed.

-  **PGO:** Fix, executing the compiled binary during Python PGO did not
   work for uninstalled Python, where the execution environment setup
   was missing. It is now executed via a script if necessary, and
   internal ``NUITKA_*`` environment variables are no longer passed to
   it, since they could cause the created binary to fail at runtime.

-  **Onefile:** Fix, memory issues with parallel zstandard compression
   are now avoided on 32 bit Python in general, since the check is based
   on the Python itself rather than the x86 architecture, and Android
   32/64 bit detection was corrected.

-  **Onefile:** Fix, manually sent signals were not forwarded to the
   Python process in onefile mode, and on non-Windows the child process
   was not terminated on them at all. It now distinguishes signals from
   the terminal, forwarding only manually sent ones, terminates the
   child process on non-Windows, and suppresses duplicated ``SIGINT``
   delivery to the child.

-  **Report:** Fix, could crash when writing the report before the build
   directory was created.

-  **Zig:** Fix, need to use the newest ``zig`` on macOS.

-  **Zig:** Fix, produced binaries for the native CPU architecture of
   the compilation machine by default, making them not portable to older
   machines. Nuitka now creates machine portable binaries by default,
   with the new ``--target-arch`` option allowing to select a higher
   baseline ISA for speed.

-  **NoGil:** Fix, frame objects are now owned by the frame object
   rather than the generator.

-  **NoGil:** Fix, clearing list objects now stores the item pointer
   atomically and frees with shared-aware allocation in GIL-disabled
   builds.

-  **NoGil:** Now tracks more connections in our ``tp_traverse`` methods
   of compiled types.

-  **UI:** Fix, no longer emits a false missing-file warning for
   ``--include-data-files-external``.

-  **AIX:** Added COFF dump based DLL dependency detection, with various
   fixes to the parsing, e.g. ignoring hex values and ``exp`` archive
   members, column based parsing, more error checks, and listing only
   the native architecture.

-  **AIX:** The Python DLL locating code is now more general, and a
   wrong structure entry for the ``dladdr`` helper was corrected.

Package Support
===============

-  **Standalone:** Added support for the ``pyDOE3`` package. (Added in
   4.1.1 already.)

-  **Standalone:** Added support for the ``mssql_python`` package.
   (Added in 4.1.1 already.)

-  **Standalone:** No longer proposes to recompile the
   ``charset_normalizer`` extension module. (Added in 4.1.1 already.)

-  **Standalone:** Added support for the ``emoji`` package. (Added in
   4.1.2 already.)

-  **Standalone:** Added support for the ``mitmproxy`` package. (Added
   in 4.1.2 already.)

-  **Plugins:** Fix, PyQt5 markdown data files caused errors on Linux,
   they are now excluded. (Fixed in 4.1.1 already.)

-  **Plugins:** Added support for newer ``pkg_resources`` versions,
   where the ``EggProvider`` was removed. (Added in 4.1.1 already.)

-  **Plugins:** Fix, build artifacts with ``.a``, ``.prl``, and ``.la``
   suffixes in QML directories were no longer included, now they are
   included again. (Fixed in 4.1.2 already.)

-  **Standalone:** Added automatic detection of ``cffi`` dependencies.

-  **Standalone:** Added support for newer ``scipy``.

-  **Standalone:** Added support for newer ``sqlfluff``.

-  **Standalone:** Added support for newer ``datasets``.

-  **Standalone:** Added support for newest ``toga``.

-  **Standalone:** Added a workaround for deep recursion in the
   ``univers.maven`` package, where its ``list2tuple`` function was
   replaced with a non-recursive version.

-  **Standalone:** Fix, platform specific ``gi`` modules are now
   included as well.

-  **Plugins:** Fix, added the missing ``webview.platforms.win32``
   dependency for newer ``pywebview``, and fixed accidental assignments
   instead of comparisons that caused too many modules to be included
   when Qt was used.

-  **Plugins:** Detects Qt plugin XML and webview modules automatically.

-  **Plugins:** Fix, avoided a warning when the ``gi`` module is not
   usable.

-  **Plugins:** Added support for ``Tcl`` and ``Tk`` from zip files.

-  **Plugins:** Fix, object files on Windows are now also ignored for
   ``PySide6``.

-  **macOS:** No longer needs the onefile workaround for ``PySide2``.

-  **macOS:** Added a workaround for a ``PySide6`` packaging issue.

-  **macOS:** Added a non-deployment handler for ``urllib.request``,
   catching the common case where ``certifi`` is not used.

New Features
============

-  **Python 3.14:** Pronounced Python 3.14 as officially supported.

-  **Python 3.14:** Made deferred annotations the default mode.

-  **Python 3.14:** Added support for module-level deferred annotations,
   and Python source generation for ``__annotate__`` functions.

-  **Python 3.14:** Added support for ``__annotate__`` for classes, and
   delaying class level annotations when the
   ``--experimental=deferred-annotations`` flag is given. With 4.2, this
   is the default mode. (Added in 4.1.1 already.)

-  **Python 3.14:** Added the
   ``--experimental=no-bytecode-to-compiled-fallback`` flag for
   requiring bytecode code generation to succeed.

-  **Python 3.15:** Added initial support for compiling with Python
   3.15.

-  **Python 3.7+:** Added support for ``importlib.resources.contents``
   and ``importlib.resources.is_resource``, which had been overlooked so
   far. (Added in 4.1.3 already.)

-  **Python 3.12+:** Added support for the no-argument form of
   ``importlib.resources.files()`` as well.

-  **Linux:** Added support for ``app`` mode, creating a ``.desktop``
   file for the compiled result, usable with standalone and onefile.

-  **Installer:** Added an installer for Windows via NSIS with
   ``--windows-create-installer``, and relocated the macOS DMG creation
   into the installer as ``--macos-create-installer``.

-  **Installer:** Added support for a Linux installer via AppImage with
   ``--linux-create-installer``, using ``appimagetool`` from ``PATH`` or
   a cached download.

-  **OS400:** Detects IBMi Python as a flavor.

-  **Plugins:** Added the ability to resolve variable references to
   compile-time constants during tree building, used for ``pyqtgraph``
   to resolve ``QT_LIB``, enabling dead code elimination of unused Qt
   binding branches. (Added in 4.1.3 already.)

-  **Plugins:** Added the ``onMetaPathLoaderEntryTemplate`` plugin
   method, allowing plugins to modify the template arguments used to
   generate the meta path loader entries for modules.

-  **Plugins:** Added the ability to set defines differently for onefile
   builds and backend builds.

-  **UI:** Added the ``--update-check`` option to check if a newer
   Nuitka version is available.

-  **macOS:** Added the ``--macos-app-macos-min-version`` option for the
   minimum app version, and now sets ``CFBundleVersion``.

-  **macOS:** Added the ``--macos-app-category-type`` option to set the
   app category for the app store.

-  **PGO:** Added the ``--pgo-python-error-exit`` option to control
   error-exit handling.

-  **Reports:** Added totals for C compilation and linking as well,
   reporting the accumulated user and system CPU time and module count
   of compilation, and the CPU time of linking, next to the existing
   code generation totals.

Optimization
============

-  **Python 3.14:** Added ``_zstd`` and ``_remote_debugging`` to the
   standard library modules known to never raise on import, allowing
   their imports to be optimized accordingly. (Fixed in 4.1.2 already.)

-  Replaced our uses of ``PyCallable_Check`` with a direct ``tp_call``
   NULL check, which avoids the expensive ``__call__`` attribute lookup
   fallback that ``PyCallable_Check`` does.

-  Runtime ``isinstance`` checks now use our own implementation with the
   faster type checking helpers, instead of the generic
   ``PyObject_IsInstance``.

-  Made the new style code objects the default. These are treated as
   constant objects now and remove the need for a special path to
   generate them. It reduces the generated code volume by a lot.

-  Loop value traces for the same loop are now considered the same,
   regardless of being complete or incomplete, enabling more merging of
   optimization traces.

-  The constant blob is now always created as an object file, removing
   the special Windows resource mode, and the blob creation code was
   made generic.

-  Loader tables no longer need a NULL terminator, since the entry count
   is now passed into the using code, making them more compact.

-  The shape of ``iter`` results is now always known, enabling more
   optimizations in general. As a consequence, ``os.uname()[0]``, the OS
   name, is now known at compile time, allowing platform checks based on
   it to be statically optimized.

-  Added ``enumerate`` and ``zip`` built-in nodes, in preparation of
   full optimization for them.

-  Expanded dual type operations with previously missing sub helpers,
   and fixed mistakes for existing ones.

Anti-Bloat
==========

-  Avoided more ``tkinter`` dependencies from ``PIL``. (Fixed in 4.1.1
   already.)

-  Avoided including ``matplotlib`` due to ``pandas`` plotting. (Fixed
   in 4.1.1 already.)

-  Avoided including ``setuptools_scm`` when using ``shtab``. (Fixed in
   4.1.3 already.)

-  Avoided including ``setuptools`` when using ``vcs_versioning``.
   (Fixed in 4.1.3 already.)

-  Avoided using ``click`` when using ``httpx``.

-  Avoided a ``toga`` cleanup error during program shutdown on Windows.

Organizational
==============

-  **Actions:** Introduced an "integration" branch as an intermediate
   step before develop, for PRs that are not considered fully
   merge-safe, or that may hit a hotfix release instead.

-  **Project:** Corrected a few mistakes done when changing the license,
   referencing the runtime exception everywhere and using a proper link
   to the correct version of the license file on the web. (Fixed in
   4.1.1 already.)

-  **Debian:** Made builds work inside containers that have the
   ``x-bit`` stripped from the install file, by making it an executable
   script. (Fixed in 4.1.1 already.)

-  **Release:** Fix, the inline copy of ``atomicwrites`` was still
   needed for Python 2. (Fixed in 4.1.1 already.)

-  **UI:** Fix, duplicate data file targets were not detected, which now
   warns and uses the first variant. (Fixed in 4.1.1 already.)

-  **RPM:** Fix, the inline copy of ``atomicwrites`` was still needed
   for the update check, and is no longer executed during RPM builds.
   (Fixed in 4.1.3 already.)

-  **Release:** Better error message for build failures in the PyPI
   release script.

-  **Zed:** Added autoformatting on save for source files and Nuitka
   Package Configuration files.

-  **AI:** Added the ``--assume-yes-for-downloads`` flag to autoformat
   commands.

-  **AI:** Expanded agent guidance with a verification matrix, skill
   index, and syntax restrictions.

-  **AI:** Made it clear that the issue template is to be followed
   strictly by AI assistants, and that issues ignoring it will be closed
   as invalid.

-  **AI:** Disallowed local imports unless necessary.

-  **AI:** Pointed to the CMD files for repo tools on Windows.

-  **AI:** Modernized the agent config, removing cursor compatibility,
   splitting rules into multiple files, and dropping OpenAI and Gemini
   specific files.

-  **Visual Code:** Also generated a clangd config for the OS/Python
   combination.

-  **Visual Code:** No longer started the pylint check automatically.

-  **Modules:** Merged upstream enhancements into the inline ``stubgen``
   copy, improving the generated type stubs.

-  **Actions:** Enabled Python 3.14 in CI.

-  **Actions:** Dropped an unneeded requirements file installation in
   CI.

-  **Docs:** Updated the man pages with the new CodeMeter plugin
   options.

-  **Plugins:** Added separate ``plugin-warning`` and ``plugin-error``
   levels for plugin messages in package configuration, allowing plugins
   to report errors.

-  **UI:** Added ``{PYTHON_VERSION}`` and ``{PYTHON_VERSION_FULL}``
   variables for project expansion, expanding to e.g. ``3.10`` and
   ``3.10.11`` respectively.

-  **Debugging:** Added the ``--devel-no-bytecode-to-compiled-fallback``
   option to check coverage.

-  **Quality:** Added checker tools for pyright, basedpyright, ruff, and
   clangd, plus initial cleanups for fewer linter errors.

-  **Quality:** Added ``--assume-yes-for-downloads`` support to the
   checker tools.

-  **Quality:** Use PyLint from the private pip space.

-  **Quality:** Autoformat now removes empty module configurations from
   the YAML package configuration, which had accumulated when config
   features were removed.

-  **Quality:** The autoformat tool now outputs the diff when generated
   files would change with the ``--check`` option.

-  **Quality:** Autoformat converts em-dashes to regular dashes in C
   files.

-  **Quality:** Autoformat removes the spaces between words in
   ``spell-checker: ignore`` lines.

-  **Quality:** The repo ruff configuration no longer formats, since our
   own autoformat is used, and more unwanted warnings were disabled.

-  **Quality:** Autoformat now respects the exclusion of certain areas
   for JSON files and image files too, which it previously formatted and
   optimized regardless.

-  **Quality:** The git pre-push hook no longer fails on submodules that
   are not checked out, skipping the missing files.

-  **Quality:** The YAML checker no longer outputs traces on success,
   only reporting problems, and the autoformat progress bar total was
   improved.

Tests
=====

-  Disabled parts of the ``pkgutil_usage`` test with newer
   ``pkg_resources`` versions that lost some features. (Fixed in 4.1.1
   already.)

-  Ignored clang download warnings in output comparisons as well. (Fixed
   in 4.1.1 already.)

-  Ignored differences from messages about Qt font usage in output
   comparisons. (Fixed in 4.1.1 already.)

-  Rejected using ``--all`` and ``--pattern`` at the same time in the
   test runner. (Fixed in 4.1.1 already.)

-  **macOS:** Ignored the ``libffi-trampolines.dylib`` system library
   used by Python 3.14 in test comparisons. (Fixed in 4.1.1 already.)

-  **Debugging:** Fix, deep hashing checks failed with active
   exceptions, which was relatively easy to trigger, e.g. with
   ``SystemExit`` being set. (Fixed in 4.1.1 already.)

-  Added support for compiled-only and uncompiled-only exclusive output
   lines to the output comparison tool, allowing tests of
   Nuitka-exclusive features while still comparing the rest of the
   output.

-  Allowed file accesses under system library paths in tests for the
   Debian Python flavor, since its Python relies on system-packaged
   libraries.

-  No longer update resume information for "only" search mode runs.

-  **Python 3.11+:** Normalized traceback comparison by dropping the PEP
   657 caret lines from CPython's output, which Nuitka does not produce,
   and stripping blank lines between frames.

-  Added ``--no-debug-immortal-assumptions`` to PySide tests.

-  **Linux:** Allowed reading the ``/usr/share/zoneinfo`` directory
   itself in test file access checks, not just paths below it, since the
   system time zone info lives there.

-  Added app bundle mode and signature verification to the comparison
   test tool, where the signature is verified before running, since some
   programs like Qt WebEngine modify themselves on launch.

-  **Python 3.15:** Added support for running tests with it.

-  Added a ``wait_for`` condition for test cases of ``nuitka-watch``,
   where a case is skipped until the condition is met, used e.g. to wait
   for pip installs to start working.

Cleanups
========

-  Fixed pylint warnings in the coverage rendering tool. (Fixed in 4.1.1
   already.)

-  **Quality:** Enforced the required versions for the private pipspace
   packages used for YAML formatting. (Fixed in 4.1.2 already.)

-  Fixed the styling of links in informational messages, as the
   underline of the link was not reset and leaked into the following
   text. (Fixed in 4.1.3 already.)

-  **Quality:** Updated to the latest ``ruamel.yaml`` package and
   stopped using its private interface. (Fixed in 4.1.3 already.)

-  Generated internal class names in the node code now start with an
   underscore, so it is obvious they must not be used directly, and the
   stable alias names should be used instead.

-  Cleaned up the pylint watching code.

-  **Watch:** The ``nuitka-watch`` tool retries git operations on all
   platforms.

-  **Watch:** The ``nuitka-watch`` tool outputs which pip update failed.

-  **Watch:** The ``nuitka-watch`` tool writes XML reports like
   ElementTree does.

-  **Watch:** Improved the automatic staging of changes of
   ``nuitka-watch``.

-  The warning about a missing ``clang-format`` binary now uses the
   shared once-per-warning mechanism, instead of a hand-coded flag.

-  Completed the finalization of dead trailing statements, so that
   removed dead statements free their nodes properly when optimization
   removes them.

-  Nuitka's internal value hashing is now stable for dict values, with
   sorted items, where previously the insertion order was used. Since
   dicts with the same contents can have different insertion orders,
   equal dicts could hash differently, which matters for reproducible
   builds and caching, preparing this for future use.

-  The Jinja2 inline copy no longer imports the ``pkg_resources`` inline
   copy unless ``PackageLoader`` is used.

-  **Windows:** ``pdb`` files included as data files are now properly
   traced, avoiding warnings in onefile mode, and allowing manual
   copying of such files to be rejected in the future.

Summary
=======

This release makes Python 3.14 officially supported, with deferred
annotations becoming the default there, adds new installers for Windows
and Linux AppImage and Linux ``app`` mode for desktop integration, and
provides initial, experimental Python 3.15 support.

The Python source generation for ``__annotate__`` functions might lead
the way to better package support where source code is required
elsewhere.

The new style code objects became the default, greatly reducing the
generated code volume, and constant blobs are now always object files,
removing the special Windows resource mode. Optimization work continues
with faster type checks, more merging of optimization traces, and
statically known shapes of ``iter`` results, making e.g. the OS name
from ``os.uname()`` a compile time constant.

New ``enumerate`` and ``zip`` built-in nodes prepare for inline
optimized re-formulations of them in future releases, promising exciting
performance improvements, but for now the gains are not that much yet.

Python 3.15 support is experimental at best (with that version not being
final yet), and merely initial, more work will be needed to get there.

********************
 Nuitka Release 4.1
********************

This release adds many new features and corrections with a focus on
async code compatibility, missing generics features, and Python 3.14
compatibility and Python compilation scalability yet again.

Bug Fixes
=========

-  **Python 3.14:** Fix, decorators were breaking when disabling
   deferred annotations. (Fixed in 4.0.1 already.)

-  Fix, nested loops could have wrong traces lead to mis-optimization.
   (Fixed in 4.0.1 already.)

-  **Plugins:** Fix, run-time check of package configuration was
   incorrect. (Fixed in 4.0.1 already.)

-  **Compatibility:** Fix, ``__builtins__`` lacked necessary
   compatibility in compiled functions. (Fixed in 4.0.1 already.)

-  **Distutils:** Fix, incorrect UTF-8 decoding was used for TOML input
   file parsing. (Fixed in 4.0.1 already.)

-  Fix, multiple hard value assignments could cause compile time
   crashes. (Fixed in 4.0.1 already.)

-  Fix, string concatenation was not properly annotating exception
   exits. (Fixed in 4.0.2 already.)

-  **Windows:** Fix, ``--verbose-output`` and ``--show-modules-output``
   did not work with forward slashes. (Fixed in 4.0.2 already.)

-  **Python 3.14:** Fix, there were various compatibility issues
   including dictionary watchers and inline values. (Fixed in 4.0.2
   already.)

-  **Python 3.14:** Fix, stack pointer initialization to ``localsplus``
   was incorrect to avoid garbage collection issues. (Fixed in 4.0.2
   already.)

-  **Python 3.12+:** Fix, generic type variable scoping in classes was
   incorrect. (Fixed in 4.0.2 already.)

-  **Python 3.12+:** Fix, there were various issues with function
   generics. (Fixed in 4.0.2 already.)

-  **Python 3.8+:** Fix, names in named expressions were not mangled.
   (Fixed in 4.0.2 already.)

-  **Plugins:** Fix, module checksums were not robust against quoting
   style of module-name entry in YAML configurations. (Fixed in 4.0.2
   already.)

-  **Plugins:** Fix, doing imports in queried expressions caused
   corruption. (Fixed in 4.0.2 already.)

-  **UI:** Fix, support for ``uv_build`` in the ``--project`` option was
   broken. (Fixed in 4.0.2 already.)

-  **Compatibility:** Fix, names assigned in assignment expressions were
   not mangled. (Fixed in 4.0.2 already.)

-  **Python 3.12+:** Fix, there were still various issues with function
   generics. (Fixed in 4.0.3 already.)

-  **Clang:** Fix, debug mode was disabled for clang generally, but only
   ClangCL and macOS Clang didn't want it. (Fixed in 4.0.3 already.)

-  **Zig:** Fix, ``--windows-console-mode=attach|disable`` was not
   working when using Zig. (Fixed in 4.0.3 already.)

-  **macOS:** Fix, yet another way self dependencies can look like,
   needed to have support added. (Fixed in 4.0.3 already.)

-  **Python 3.12+:** Fix, generic types in classes had bugs with
   multiple type variables. (Fixed in 4.0.3 already.)

-  **Scons:** Fix, repeated builds were not producing binary identical
   results. (Fixed in 4.0.3 already.)

-  **Scons:** Fix, compiling with newer Python versions did not fall
   back to Zig when the developer prompt MSVC was unusable, and error
   reporting could crash. (Fixed in 4.0.4 already.)

-  **Zig:** Fix, the workaround for Windows console mode ``attach`` or
   ``disable`` was incorrectly applied on non-Windows platforms. (Fixed
   in 4.0.4 already.)

-  **Standalone:** Fix, linking with Python Build Standalone failed
   because ``libHacl_Hash_SHA2`` was not filtered out unconditionally.
   (Fixed in 4.0.4 already.)

-  **Python 3.6+:** Fix, exceptions like ``CancelledError`` thrown into
   an async generator awaiting an inner awaitable could be swallowed,
   causing crashes. (Fixed in 4.0.4 already.)

-  Fix, not all ordered set modules accepted generators for update.
   (Fixed in 4.0.5 already.)

-  **Plugins:** Disabled warning about rebuilding the ``pytokens``
   extension module. (Fixed in 4.0.5 already.)

-  **Standalone:** Filtered ``libHacl_Hash_SHA2`` from link libs
   unconditionally. (Fixed in 4.0.5 already.)

-  **Debugging:** Disabled unusable unicode consistency checks for
   Python versions 3.4 to 3.6. (Fixed in 4.0.5 already.)

-  **Python3.12+** Avoided cloning call nodes on class level which
   caused issues with generic functions in combination with decorators.
   (Added in 4.0.5 already.)

-  **Python 3.12+:** Added support for generic type variables in ``async
   def`` functions. (Added in 4.0.5 already.)

-  **UI:** Fix, flushing outputs for prompts was not working in all
   cases when progress bars were enabled. (Fixed in 4.0.6 already.)

-  **UI:** Fix, unused variable warnings were missing at C compile time
   when using ``zig`` as a C compiler. (Fixed in 4.0.6 already.)

-  **Scons:** Fix, forced stdout and stderr paths as a feature was
   broken. (Fixed in 4.0.6 already.)

-  Fix, replacing a branch did not accurately track shared active
   variables causing optimization crashes. (Fixed in 4.0.7 already.)

-  **macOS:** Fix, failed to remove extended attributes because files
   need to be made writable first. (Fixed in 4.0.7 already.)

-  Fix, dict ``pop`` and ``setdefault`` using with ``:=`` rewrites
   lacked exception-exit annotations for un-hashable keys. (Fixed in
   4.0.8 already.)

-  **Python 3.13:** Fix, the ``__parameters__`` attribute of generic
   classes was not working. (Fixed in 4.0.8 already.)

-  **Python 3.11+:** Fix, starred arguments were not working as type
   variables. (Fixed in 4.0.8 already.)

-  **Python2:** Fix, ``FileNotFoundError`` compatibility fallback
   handling was not working properly. (Fixed in 4.0.8 already.)

-  **Compatibility:** Fix, loop ownership check in value traces was
   missing, causing issues with nested loops.

-  **Windows:** Improved ``--windows-console-mode=attach`` to properly
   handle console handles, enabling cases like ``os.system`` to work
   nicely.

-  **Python2:** Fix, there was a compatibility issue where providing
   default values to the ``mkdtemp`` function was failing.

-  **Windows:** Fix, there were spurious issues with C23 embedding in
   32-bit MinGW64 by switching to ``coff_obj`` resource mode for it as
   well.

-  **Plugins:** Fix, the ``post-import-code`` execution could fail
   because the triggering sub-package was not yet available in
   ``sys.modules``.

-  **UI:** Fix, listing package DLLs with ``--list-package-dlls`` was
   broken due to recent plugin lifecycle changes.

-  **UI:** Fix, ``--list-package-exe`` was not working properly on
   non-Windows platforms failing to detect executable files correctly.

-  **UI:** Handled paths starting with ``{PROGRAM_DIR}`` the same as a
   relative path when parsing the ``--onefile-tempdir-spec`` option.

-  **Plugins:** Followed multiprocessing ``forkserver`` changes for
   newer Python versions.

-  **Python 3.12+:** Fix, generic class type parameters handling was
   incorrect.

-  **Python 3.12:** Fix, deferred evaluation of type aliases was
   failing.

-  **Python 3.12+:** Aligned ``sum`` built-in float summation with
   CPython's compensated sum for better accuracy.

-  **Python 3.10+:** Fix, uncompiled coroutine ``throw()`` return
   handling was incorrect, restoring completed coroutine results via
   ``StopIteration.value`` rather than exposing them as ordinary return
   values to the outer await chain.

-  **Python 3.13+:** Fix, uncompiled coroutine ``cancel()/await``
   suspension handling was incorrect, improved to ensure integration
   compatibility.

-  **macOS:** Made finding ``create-dmg`` more robustly by also checking
   the Homebrew path for Intel and from ``PATH`` properly.

-  **Compatibility:** Fix, class frames were not exposing frame locals.

-  **UI:** Detected ``static-libpython`` problems, which affected some
   forms of Anaconda.

-  **Distutils:** Rejected ``--project`` mixed with ``--main`` arguments
   as it is not useful.

-  **macOS:** Fix, ``zig`` from ``PATH`` or from ``ziglang`` was not
   being used.

-  **Distutils:** Fix, the wrong ``module-root`` config value was being
   checked for ``uv`` build backend.

-  **macOS:** Fix, was attempting to change removed (rejected) DLLs,
   which of course failed and errored out.

-  **Python 3.14:** Fix, tuple reuse was not fully compatible,
   potentially causing crashes due to outdated hash caches.

-  Fix, fake modules were still being attempted to located when imported
   by other code, which could conflict with existing modules.

-  **Python 3.5+:** Fix, failed to send uncompiled coroutines the sent
   in value in ``yield from``.

-  Fix, older ``gcc`` compilers lacking newer intrinsic methods had
   compilation issues that needed to be addressed.

-  **Standalone:** Fix, multiphase module extension modules with
   post-load code were not working properly.

-  Fix, Avoid using the non-inline copy of ``pkg_resources`` with the
   inline copy of Jinja2. These could mismatch and cause errors.

-  Fix, loops could make releasing of previous values very unclear,
   causing optimization errors.

-  Fix, ``incbin`` resource mode was not working with old ``gcc`` C++
   fallback.

-  **Python 3.4 to 3.6:** Fix, bytecode demotion was not working
   properly for these versions, also bytecode only files not working.

-  **Plugins:** Added a check for the broken ``patchelf`` versions 0.10
   and 0.11 to prevent breaking Qt plugins.

-  **Android:** Allowed ``patchelf`` version 0.18 on Android.

-  **Windows:** Fix, the header path for self uninstalled Python was not
   detected correctly.

-  **Release:** Fix, inclusion of the ``pkg_resources`` inline copy for
   Python 2 to source distributions was missing.

-  **UI:** Detected the OBS versions of SUSE Linux better.

-  **Suse:** Allowed using ``patchelf`` 0.18.0 there too.

-  **Python 3.11:** Fix, package and module dicts were not aligned close
   enough to avoid a CPython bug.

-  Fix, unbound compiled methods could crash when called without an
   object passed.

-  **Standalone:** Fix, multiphase module extension modules with
   postload. (Fixed in 4.0.8 already.)

-  **Onefile:** Fix, while waiting for the child, it may already be
   terminated.

-  **macOS:** Removed existing absolute rpaths for Homebrew and
   MacPorts.

-  **Python 3.14:** Avoided warning in CPython headers.

-  **Python 3.14:** Followed allocator changes more closely.

-  **Compatibility:** Avoided using ``pkg_resources`` for Jinja2
   template location for loading.

-  **No-GIL:** Applied some bug fixes to get basic things to work.

Package Support
===============

-  **Standalone:** Add support for newer ``paddle`` version. (Added in
   4.0.1 already.)

-  **Standalone:** Add workaround for refcount checks of ``pandas``.
   (Fixed in 4.0.1 already.)

-  **Standalone:** Add support for newer ``h5py`` version. (Added in
   4.0.2 already.)

-  **Standalone:** Add support for newer ``scipy`` package. (Added in
   4.0.2 already.)

-  **Plugins:** Revert accidental ``os.getenv`` over ``os.environ.get``
   changes in anti-bloat configurations that stopped them from working.
   Affected packages are ``networkx``, ``persistent``, and
   ``tensorflow``. (Fixed in 4.0.5 already.)

-  **Standalone:** Added missing DLLs for ``openvino``. (Added in 4.0.7
   already.)

-  Enhanced the package configuration YAML schema by adding the
   ``relative_to`` parameter for ``from_filenames`` DLL specification,
   avoiding error-prone purely relative paths.

-  **Standalone:** Fix, ``flet_desktop`` app assets were missing, now
   preserving the packaged runtime and sidecar DLLs.

-  **Standalone:** Added support for the ``tyro`` package.

-  **Standalone:** Added data files for the ``perfetto`` package.

-  **Standalone:** Added support for ``anyio`` process forking.

-  **Standalone:** Added support for the ``plotly.graph`` package.

-  **Anaconda:** Fix, dependencies for the ``numpy`` conda package on
   Windows were incorrect.

-  **Plugins:** Enhanced the auto-icon hack in PySide6 to use compatible
   class names.

-  **Standalone:** Fix, Qt libraries were duplicated with ``PySide6``
   WebEngine framework support on macOS.

-  **Plugins:** Fix, automatic detection of ``mypyc`` runtime
   dependencies was including all top level modules of the containing
   package by accident. (Fixed in 4.0.5 already.)

-  **Anaconda:** Fix, ``delvewheel`` plugin was not working with Python
   3.8+. This enhances compatibility with installed PyPI packages that
   use it for their DLLs. (Fixed in 4.0.6 already.)

-  **Plugins:** Fix, our protection workaround could confuse methods
   used with ``PySide6``.

New Features
============

-  **UI:** Added the ``--recommended-python-version`` option to display
   recommended Python versions for supported, working, or commercial
   usage.

-  **UI:** Add message to inform users about ``Nuitka[onefile]`` if
   compression is not installed. (Added in 4.0.1 already.)

-  **UI:** Add support for ``uv_build`` in the ``--project`` option.
   (Added in 4.0.1 already.)

-  **Onefile:** Allow extra includes as well. (Added in 4.0.2 already.)

-  **UI:** Add ``nuitka-project-set`` feature to define project
   variables, checking for collisions with reserved runtime variables.
   (Added in 4.0.2 already.)

-  **Scons:** Added new option to select ``--reproducible`` builds or
   not. (Added in 4.0.6 already.)

-  **Python 3.10+:** Added support for
   ``importlib.metadata.package_distributions()``. (Added in 4.0.8
   already.)

-  **Plugins:** Added support for the multiprocessing ``forkserver``
   context. (Added in 4.0.8 already, for 4.1 Python 3.6 and earlier, as
   well as 3.14 support were added too.)

-  **Reports:** Added structured resource usage (``rusage``) performance
   information to compilation reports.

-  **Reports:** Included individual module-level C compiler caching
   (``ccache``/``clcache``) statistics in compilation reports.

-  Added support for detecting and correctly resolving the Python prefix
   for the ``PyEnv on Homebrew`` Python flavor.

-  **macOS:** Added support for ``rusage`` information for Scons.

-  **UI:** Added the ``__compiled__.extension_filename`` attribute to
   give the real filename of the containing extension module.

-  **Windows:** Added support for ``--clang`` or ARM. (Added in 4.0.8
   already.)

-  **Windows:** Added support for resources names as not just integers,
   important when we copy them from template files.

-  **MacPorts:** Added basic support for this Python flavor. More work
   will be needed to get it to work fully though.

Optimization
============

-  Avoid including ``importlib._bootstrap`` and
   ``importlib._bootstrap_external``. (Added in 4.0.1 already.)

-  **Linux:** Cached the ``syscall`` used for time keeping during
   compilation to avoid loading ``libc`` for each trace. (Added in 4.0.8
   already.)

-  **UI:** Output a warning for modules that remain unfinished after the
   third optimization pass.

-  Added an extra micro pass trigger when new variables are introduced
   or variable usage changes severely, ensuring optimizations are fully
   propagated, avoiding unnecessary extra full passes.

-  Provided scripts to compile Python statically with PGO tailored for
   Nuitka on Linux, Windows, and macOS.

-  Added support for running the Data Composer tool from a compiled
   Nuitka binary without spawning an uncompiled Python process.

-  Enhanced the usage of ``vectorcall`` for ``PyCFunction`` objects by
   directly checking for its presence instead of relying purely on
   flags, allowing more frequent use of this faster execution path.

-  Cached frequently used declarations for top-level variables to speed
   up C code generation.

-  Sped up trace collection merging by avoiding unnecessary set creation
   and using a set instead of a list for escaped traces.

-  Optimized plugin hook execution by tracking overloaded methods and
   added an option to show plugin usage statistics.

-  Improved performance of module location by avoiding unnecessary
   module name reconstruction and redundant filesystem checks for
   pre-loaded packages.

-  Improved the caching of distribution name lookups to effectively
   avoid repeated IO operations across all package types.

-  **Plugins:** Cached callback plugin dispatch for
   ``onFunctionBodyParsing`` and ``onClassBodyParsing`` to skip argument
   computation when no plugin overrides them.

-  **Python 3.13:** Handled sub-packages of ``pathlib`` as hard modules.

-  Handled hard attributes through merge traces as well.

-  Made constant blobs more compact by avoiding repeated identifiers and
   unnecessary fields.

-  Enhanced Python compilation scripts further. (Fixed in 4.0.8
   already.)

-  Recognized late incomplete variables better. (Fixed in 4.0.8
   already.)

-  Made constant blobs more compact. (Fixed in 4.0.8 already.)

-  Optimized calls with only constant keywords and variable posargs too.

Anti-Bloat
==========

-  Fix, memory bloat occurred when C compiling ``sqlalchemy``. (Fixed in
   4.0.2 already.)

-  Avoid using ``pydoc`` in ``PySimpleGUI``. (Added in 4.0.2 already.)

-  Avoided using ``doctest`` from ``zodbpickle``. (Added in 4.0.5
   already.)

-  Avoided inclusion of ``cython`` when using ``pyav``. (Added in 4.0.7
   already.)

-  Avoided including ``typing_extensions`` when using ``numpy``. (Added
   in 4.0.7 already.)

Organizational
==============

-  **UI:** Relocated the warning about the available source code of
   extension modules to be evaluated at a more appropriate time.

-  **Debian:** Remove recommendation for ``libfuse2`` package as it is
   no longer useful.

-  **Debian:** Used ``platformdirs`` instead of ``appdirs``.

-  **Debugging:** Removed Python 3.11+ restriction for ``clang-format``
   as it is available everywhere, even Python 2.7, and we still want
   nicely formatted code when we read things. (Added in 4.0.6 already.)

-  Removed no longer useful inline copy of ``wax_off``. We have our own
   stubs generator project.

-  **Release:** Added missing package to the CI container for building
   Nuitka Debian packages.

-  **Developer:** Updated AI instructions for creating Minimal
   Reproducible Examples (MRE) to skip unneeded C compilation.

-  **Debugging:** Added an internal function for checking if a string is
   a valid Python identifier.

-  **AI:** Added a task in Visual Studio Code to export the currently
   selected Python interpreter path to a file, making it available as
   "python" and "pip" matching the selected interpreter. This makes it
   easier to use a specific version with no instructions needed.

-  **AI:** Updated the rules to instruct AI to only generate useful
   comments that add context not present in the code.

-  **Containers:** Added template rendering support for Jinja2 (``.j2``)
   container files in our internal Podman tools.

-  **Projects:** Clarified the current status and rationale of Python
   2.6 support in the developer manual.

-  **Debugging:** Added experimental flag
   ``--experimental=ignore-extra-micro-pass`` to allow ignoring extra
   micro pass detection.

-  **Visual Code:** Added integration scripts for ``bash`` and ``zsh``
   autocompletion of Nuitka CLI options. These are now also integrated
   into Visual Studio Code terminal profiles and the Debian package.

-  **RPM:** Included the Python compile script for Linux.

-  **RPM:** Removed the requirement for ``distutils`` in the spec.

Tests
=====

-  Install only necessary build tools for test cases.

-  Avoided spurious failures in reference counting tests due to Python
   internal caching differences. (Fixed in 4.0.3 already.)

-  Fix, the parsing of the compilation report for reflected tests was
   incorrect.

-  **Python 3.14:** Ignored a syntax error message change.

-  **Python 3.14:** Added test execution support options to the main
   test runner to use this version as well.

-  Fix, the runner binary path was mishandled for the third pass of
   reflected compilations.

-  Removed the usage of obsolete plugins in reflected compilation tests.

-  **Debugging:** Prevented boolean testing of ``namedtuples`` to avoid
   unexpected bugs.

-  Added the ``Test`` suffix to syntax test files and disabled "python"
   mode and spell checking for them to resolve issues reported in IDEs.

-  Fix, newline handling in diff outputs from the output comparison tool
   was incorrect.

-  Covered ``post-import-code`` functionality with a new subpackage test
   case.

-  Prevented the program test suite from running an unnecessary variant
   to save execution time.

-  **macOS:** Ignored differences from GUI framework error traces in
   headless runs in output comparisons.

-  Reflected test for Nuitka, where it compiles itself and compares its
   operation has been restored to functional state.

-  Used the new method to clear internal caches if available for
   reference counts.

-  Disabled running nested loops test with Python 2.6.

-  **Containers:** Detected Python 2 defaulting containers in Podman
   tooling.

Cleanups
========

-  **UI:** Fix, there was a double space in the Windows Runtime DLLs
   inclusion message. (Fixed in 4.0.1 already.)

-  **Onefile:** Separated files and defines for extra includes for
   onefile boot and Python build.

-  **Scons:** Provided nicer errors in case of "unset" variables being
   used, so we can tell it.

-  Refactored the process execution results to correctly utilize our
   ``namedtuples`` variant, that makes it easier to understand what code
   does with the results.

-  **Quality:** Enabled automatic conversion of em-dashes and en-dashes
   in code comments to the autoformat tool. AI won't stop producing them
   and they can cause ``SyntaxError`` for older Python versions, nor is
   unnecessarily using UTF-8 welcome.

-  Ensured that cloned outline nodes are assigned their correct names
   immediately upon creation, that avoids inconsistencies during their
   creation.

-  **Quality:** Updated to the latest versions of ``black`` and adopted
   a faster ``isort`` execution by caching results.

-  **Quality:** Modified the PyLint wrapper to exit gracefully instead
   of raising an error when no matching files require checking.

-  **Quality:** Avoided checking YAML package configuration files twice,
   since autoformat already handles them.

-  **Quality:** Ensured that YAML package configuration checks output
   the original filename instead of the temporary one when a failure
   occurs.

-  **Quality:** Prevented pushing of tags from triggering git pre-push
   quality checks.

-  **Quality:** Silenced the output of ``optipng`` and ``jpegoptim``
   during image optimization auto-formatting.

-  **Visual Code:** Added the generated Python alias path file to the
   ignore list.

-  **Quality:** Enabled auto-formatting for the Nuitka devcontainer
   configuration file.

-  **Watch:** Avoided absolute paths in compilation to make reports more
   comparable across machines.

-  **Quality:** Changed ``mdformat`` checks to run only once and
   silently.

-  **Scons:** Disabled format security errors in debug mode and moved
   Python-related warning disables into common build setup code.

-  **Quality:** Updated to the latest ``deepdiff`` version.

-  **Scons:** Avoided MSVC telemetry since it can produce outputs that
   break CI.

-  **Debugging:** Enhanced non-deployment handler for importing excluded
   modules.

-  Split import module finding functionality into more pieces for
   enhanced readability.

-  **Debugging:** Added more assertions for constants loading and
   checking.

-  **macOS:** Dropped the ``universal`` target arch.

-  **Debugging:** Added more traces for deep hash verification.

Summary
=======

This release builds on the scalability improvements established in 4.0,
with enhanced Python 3.14 support, expanded package compatibility, and
significant optimization work.

The ``--project`` option seems usable now.

Python 3.14 support remains experimental, but only barely made the cut,
and probably will get there in hotfixes. Some of the corrections came in
so late before the release, that it was just not possible to feel good
about declaring it fully supported just yet.

********************
 Nuitka Release 4.0
********************

This release is a major release with many new features and the long
wanted improvements for scalability of the Python compilation.

Bug Fixes
=========

-  **Accelerated:** The enhanced detection for uninstalled Anaconda and
   WinPython was not fully working. (Fixed in 2.8.1 already.)

-  **Onefile:** Fixed an issue in DLL mode where signal handlers were
   not being registered, which could prevent proper program termination
   on signals like CTRL-C. (Fixed in 2.8.1 already.)

-  **Windows:** Fixed incorrect handling of forward slashes in cache
   directory paths, which caused issues with Nuitka-Action. (Fixed in
   2.8.1 already.)

-  **UI:** The ``--output-dir`` option was not being honored in
   accelerated mode when ``--output-filename`` was also provided. (Fixed
   in 2.8.2 already.)

-  **UI:** The ``--output-filename`` option help said it wouldn't work
   for standalone mode when in fact it did for a while already. (Fixed
   in 2.8.2 already.)

-  **Onefile:** On **Windows**, fixed a crash when using
   ``--output-dir`` where it was checking for the wrong folder to exist.
   (Fixed in 2.8.2 already.)

-  **macOS:** Fixed a crash that could occur when many package-specific
   directories were used, which could lead to the ``otool`` command line
   being too long. (Fixed in 2.8.2 already.)

-  **Standalone:** For the "Python Build Standalone" flavor, ensured
   that debug builds correctly recognize all their specific built-in
   modules, preventing potential errors. (Fixed in 2.8.4 already.)

-  **macOS:** Fixed an issue where ``$ORIGIN`` r-paths were set but
   ended up unused, which in some cases caused errors by exhausting the
   header space and preventing the build entirely. (Fixed in 2.8.5
   already.)

-  **macOS:** Fixed an issue to ensure the system ``xattr`` binary is
   used.

   Otherwise, using ``arch -x86_64 python`` for compilation could fail
   when some packages are installed that provide ``xattr`` as well,
   because that might be an ``arm64`` binary only and would not work.
   (Fixed in 2.8.5 already.)

-  **UI:** Fixed a misleading typo in the rejection message for
   unsupported Python 3.13.4. (Fixed in 2.8.5 already.)

-  **Accelerated:** The runner scripts ``.cmd`` or ``.sh`` now are also
   placed respecting the ``--output-filename`` and ``--output-dir``
   options. (Fixed in 2.8.5 already.)

-  **Plugins:** Ensured that plugins detected by namespace usage are
   also activated in module mode. (Fixed in 2.8.5 already.)

-  **Standalone:** Fixed an issue where non-existent packages listed in
   ``top_level.txt`` files could cause errors during metadata
   collection. (Fixed in 2.8.6 already.)

-  **Standalone:** Corrected the classification of the ``site`` module,
   which was previously treated as a standard library module in some
   cases. (Fixed in 2.8.6 already.)

-  **Windows:** Ensured that temporary link libraries and export files
   created during compilation are properly deleted, preventing them from
   being included in the standalone distribution. (Fixed in 2.8.6
   already.)

-  **Python3.14:** Adapted to core changes by no longer inlining
   ``hacl`` code for this version. (Fixed in 2.8.6 already.)

-  **Python 3.14:** Follow allocator changes and immortal flags changes.

-  **Python 3.14:** Follow GC changes for compiled frames as well.

-  **Python 3.14:** Catch attempts to clear a compiled suspended frame
   object.

-  Fixed a potential mis-optimization for uses of ``locals()`` when
   transforming the variable name reference call. (Fixed in 2.8.6
   already.)

-  **Module:** Fixed ``pkgutil.iter_modules`` not working when loading a
   module into a namespace. (Fixed in 2.8.7 already.)

-  **Reports:** Fixed a crash when creating the compilation report
   before the source directory is created. (Fixed in 2.8.7 already.)

-  **Standalone:** Fixed ignoring of non-existent packages from
   ``top_level.txt`` for metadata. (Fixed in 2.8.7 already.)

-  **UI:** The ``--no-progress-bar`` option was not disabling the
   **Scons** progress bars. (Fixed in 2.8.7 already.)

-  **UI:** Fixed an exception in the ``tqdm`` progress bar during
   process shutdown. (Fixed in 2.8.7 already.)

-  **Windows:** Fixed incorrect ``sys.executable`` value in onefile DLL
   mode. (Fixed in 2.8.9 already.)

-  **Python3.14:** Added missing implicit dependency for ``_ctypes`` on
   **Windows**. (Fixed in 2.8.9 already.)

-  **Python3.13+:** Fixed missing export of ``PyInterpreter_*`` API.

-  **Python3.14:** Adapted to change in evaluation order of ``__exit__``
   and ``__enter__``.

-  **Multiprocessing:** Fixed issue where ``sys.argv`` was not yet
   corrected when ``argparse`` was used early in spawned processes.

-  **Scons:** Fixed an issue where Zig was not used as a fallback when
   MinGW64 was present but unusable.

-  **Windows:** Made onefile binary work on systems without runtime DLLs
   installed as well.

-  **Scons:** Made tracing robust against threaded outputs.

-  **Python3.12+:** Enhanced workaround for loading of extension modules
   with sub-packages to cover more cases.

-  **Scons:** Fixed missing Zig version output.

-  **Scons:** Fixed Zig detection to enforce PATH or CC usage on macOS
   instead of download, since it's not available.

-  **UI:** Fixed normalization of user paths, improving macOS support
   for reporting.

-  **Linux:** Fixed the workaround for the ``memset`` zero length
   warning, which was wrongly applied to **Clang**. Only **GCC**
   requires it, and **Clang** complained about it.

-  **Linux:** More robust fallback to ``g++`` when ``gcc`` is too old
   for C11 support.

-  **Compatibility:** Fixed a bug where ``del`` of a subscript could
   cause wrong runtime behavior due to missing control flow escape
   annotations for the subscript value itself and the index.

-  **macOS:** Fixed an issue where ``Info.plist`` user-facing
   entitlements keys mapping to multiple internal entitlements were not
   handled correctly.

-  **UI:** Ensured tracing uses at least 80 characters for very narrow
   terminals to maintain readability.

-  **Compatibility:** Fixed an issue where nested loops could have
   incorrect traces, potentially leading to mis-optimizations.

-  **Linux:** Fixed an issue where ``_XOPEN_SOURCE`` was mistakenly
   appended for Clang, causing warnings.

-  **Scons:** Improved passed variables handling by detecting ``None``
   or invalid types earlier.

-  Fixed a bug where propagating class dictionaries needed extra micro
   passes to ensure proper optimization of their traces for the new
   variables.

-  **Scons:** Fixed an issue with process spawning when using ``rusage``
   capture.

-  **Scons:** Followed the file closing behavior of the standard
   communicate closer to avoid potential hangs.

Package Support
===============

-  **Anti-Bloat:** Avoided a warning during program shutdown when using
   a compiled ``xgboost`` package. (Fixed in 2.8.1 already.)

-  **Standalone:** Added support for the ``oracledb`` package. (Fixed in
   2.8.2 already.)

-  **macOS:** Added support for newer ``PySide6`` versions. (Fixed in
   2.8.4 already.)

-  **Standalone:** Added support for including more metadata for the
   ``transformers`` package. (Fixed in 2.8.5 already.)

-  **Standalone:** Metadata from Nuitka Package Configuration is now
   only included if the corresponding package is part of the
   compilation. (Fixed in 2.8.5 already.)

-  **Standalone:** Added support for the ``win32ctypes`` package. (Fixed
   in 2.8.6 already.)

-  **Standalone:** Added support for newer versions of the ``dask``
   package. (Fixed in 2.8.6 already.)

-  **Standalone:** Added support for the ``dataparser`` package. (Added
   in 2.8.7 already.)

-  **Standalone:** Added support for ``puremagic``, ``pygments.lexers``
   and ``tomli`` in standalone mode.

-  **Standalone:** Added automatic detection of ``mypyc`` runtime
   dependencies, no need to manually configure that anymore. Also our
   configuration was often only correct for a single OS, and single
   upstream versions which is now fixed for packages having it before.

-  **Standalone:** Added support for the newer ``av`` (PyAV) package
   version.

-  **Standalone:** Added support for the ``sentry_sdk``, ``jedi``,
   ``parso``, and ``line_profiler`` packages.

-  **Standalone:** Added support for newer ``pandas`` versions.

New Features
============

-  **UI:** Added support for ``--project`` parameter to build using
   configuration from ``pyproject.toml`` (e.g. Poetry, Setuptools).

   With this, you can simply run ``python -m nuitka --project
   --mode=onefile`` and it will use the ``pyproject.toml`` or
   ``setup.py/setup.cfg`` files to get the configuration and build the
   Nuitka binary.

   Previously Nuitka could only be used for building wheels with
   ``build`` package, and for building wheels that is still the best
   way.

   The ``--project`` option is currently compatible with ``build`` and
   ``poetry`` and detects the used build system automatically.

-  **Zig:** Added experimental support for using **Zig** project's ``zig
   cc`` as a C compiler backend for **Nuitka**. This can be enabled by
   setting the ``CC`` environment variable to point to the ``zig`` or
   ``zig.exe`` executable.

-  **Reports:** Started capturing ``rusage`` for OSes that support it.

   -  Only POSIX-compliant OSes will do it (**Linux**, **macOS**, and
      all **BSD** variants), but **Android** does not.
   -  Not yet part of the actual report, as we need to figure out how to
      use and present the information.

-  **Scons:** Added experimental support for enabling Thin LTO with the
   **Clang** compiler.

-  **Standalone:** Honor ``--nofollow-import-to`` for stdlib modules as
   well.

   This allows users to manually reduce standard library usage, but it
   can also cause crashes from extension modules not prepared for the
   absence of standard library modules.

-  **Onefile:** Allowed disabling the onefile timeout and hard killing
   on CTRL-C entirely by providing
   ``--onefile-child-grace-time=infinity``.

-  **Scons:** Added newer inline copy of **Scons** which supports Visual
   Studio 2026. (Added in 2.8.7 already.)

-  **Scons:** Allowed using Python versions only partially supported for
   **Nuitka** with **Scons**. (Added in 2.8.7 already.)

-  **UI:** Added option ``--devel-profile-compilation`` for compile time
   profiling. Also renamed the old runtime profiling option
   ``--profile`` to ``--debug-profile-runtime``, that is however still
   broken.

-  **Reports:** Including CPU instr and cycle counters in timing on
   native Linux.

   -  With appropriate configuration on Linux this allows to get at very
      precise timing configuration so we can judge even small compile
      time improvements correctly. We then don't need many runs to
      average out noise from other effects.

   -  Don't use wall clock but process time for steps that are not doing
      IO like module optimization for more accurate values otherwise, it
      is however not very accurate still.

-  **Python3.12+:** Added support for function type syntax (generics).

-  **Python3.14:** Added groundwork for deferred evaluation of function
   annotations.

-  **Python3.14:** Added support for uncompiled generator integration
   which is crucial for ``asyncio`` correctness and general usability
   with modern frameworks.

-  **Debugging:** Added ``--debug-self-forking`` to debug fork bombs.

-  **Windows:** Added ``--include-windows-runtime-dlls`` option to
   control inclusion of Windows C runtime DLLs. Defaults to ``auto``.

-  **Python 3.14:** Added experimental support for deferred annotations.

-  **Plugins:** Added option ``--qt-debug-plugins`` for debugging Qt
   plugin loading.

-  **DLLs:** Added support for DLL tags to potentially control inclusion
   with more granularity.

-  **macOS:** Added support for many more protected resource
   entitlements (Siri, Bluetooth, HomeKit, etc.) to the bundle details.

-  **Python:** Added support for ``@nuitka_ignore`` decorator to exclude
   functions from compilation.

   .. code:: python

      @nuitka_ignore
      def my_cpython_func():
          # This function is not compiled, but stays bytecode
          ...

-  **UI:** Added support for merging user and standard YAML Nuitka
   package configurations, currently only including proper merging of
   implicit imports.

Optimization
============

-  Avoid making duplicate hard imports by dropping assignments if the
   variable was already assigned to the same value.

-  Found previous assignment traces faster.

   -  The assignment and ``del`` nodes were using functions to find what
      they already knew from the last micro pass. The
      ``self.variable_trace`` already kept track of the previous value
      trace situation.

   -  For matching unescaped traces we will do similar, but it's not
      really used right now, so make it only a TODO as that will
      eventually be very similar.

   -  Also speeds up the first micro pass even more, because it doesn't
      have to search and do other things. If no previous trace exists,
      none is attempted to be used.

   -  Also the common check if no by-name uses or merges of a value
      occurred was always used inverted and now should be slightly
      faster to use and allow to short-circuit.

   -  While this accelerated the first micro pass by a lot for
      per-assignment work, it mainly means to cleanup the design such
      that traces are easier to re-recognize. And this is a first step
      with immediate impacts.

-  Much faster Python passes.

   -  The "Escape" and "Unknown" traces now have their own number
      spaces. This allows doing some quick checks for a trace without
      using the actual object, but just its number.

   -  Narrow the scope of variables to the outline scope that uses them,
      so that they don't need to be dealt with in merging later code
      where they don't ever change anymore and are not used at all.

   -  When checking for unused variables, do not ask the trace
      collection to filter its traces. Instead it works off the ones
      attached to the variable already. This avoids a lot of searching
      work. It also uses a method to decide if a trace constitutes usage
      rather than a long ``elif`` chain.

-  Faster variable trace maintenance.

   -  We now trace variables in trace collection as a dictionary per
      variable with a dictionary of the versions, this is closer to our
      frequent usage per variable.

   -  That makes it a lot easier to update variables after the tracing
      is finished to know their users and writers.

   -  Requires a lot less work, but also makes work less memory local
      such that the performance gain is relatively small despite less
      work being done.

   -  It also avoids having to maintain a per-variable set for its using
      scopes.

   -  Decide presence of writing traces for parameter variables faster.

-  Avoid unnecessary micro passes.

   -  Detect variable references discarded sooner for better micro-pass
      efficiency. We were spending an extra pass on the whole module to
      stabilize the variable usage, which can end up being a lot of
      work.

   -  After a module optimization pass found no changes, we no longer
      make an extra micro pass to avoid stabilization bugs, but only
      check against it not happening in debug mode. Depending on the
      number of micro passes, this can be a relatively high performance
      gain. For the ``telethon.tl.types`` module this was a 13%
      performance gain on top.

-  For "PASS 1" of ``telethon.tl.types``, which has been one of the
   known troublemakers with many classes and type annotations, all
   changes combined improve the compilation time by 1500%.

-  Faster code generation.

   -  Indentation in generated C code is no longer performed to speed up
      code generation. To restore readability, use the new option
      ``--devel-generate-readable-code`` which will use ``clang-format``
      to format the C code.

-  Recognized module variable usages inside outlined functions that are
   in a loop, which improves the effectiveness of caching at run-time.
   (Added in 2.8.6 already.)

-  **Standalone:** Partially solved a TODO of minimizing intermediate
   directories in r-paths of ELF platforms, by only putting them there
   if the directory they point to will contain DLLs or binaries. This
   removes unused elements and reduces r-path size.

-  **Windows:** Made the caching of external paths effective, which
   significantly speeds up DLL resolution in subsequent compilations.
   (Fixed in 2.8.6 already.)

-  **macOS:** Removed extended attributes from data files as well,
   improving performance. (Fixed in 2.8.7 already.)

-  **Scons:** Stopped detecting installed **MinGW** to avoid overhead as
   it is not supported. (Fixed in 2.8.9 already.)

-  **Scons:** Added caching for MSVC information to reduce compilation
   time and if already available, use that to detect Windows SDK
   location rather that using ``vswhere.exe`` each time.

-  Avoid computing large ``%`` string interpolations at compile time.
   These could cause constants to be included in the binary as a result.

-  Avoid including ``importlib._bootstrap`` and
   ``importlib._bootstrap_external`` as they are available as frozen
   modules.

-  Fixed un-hashable dictionary keys not being properly optimized,
   forcing runtime handling.

Anti-Bloat
==========

-  Avoid including ``tzdata`` on non-Windows platforms. (Fixed in 2.8.7
   already.)

-  Avoid including ``pyparsing.testing`` in the ``pyparsing`` package.

-  Added configuration to avoid compiled via C for large generated files
   for the ``sqlfluff`` package.

Organizational
==============

-  **UI:** Don't say ``--include-data-files-external`` doesn't work in
   standalone mode.

   It actually has worked for a while, and we since renamed that option,
   but the help still said it wouldn't work in standalone mode.

-  **Debugging:** Added assertions for code object creation.

   We were getting assertions from Python when built with **Zig**, and
   these are supposed to provide those as well.

-  **Debugging:** In case of tool commands failing, output the too long
   command line if that was the error given.

-  **Anti-Bloat:** Don't allow custom ``nofollow`` modes, point the user
   to the correct option instead. This was never needed, but two ways of
   providing this user decision make no sense.

-  UI: The help text for ``--include-data-files-external`` was updated
   to reflect that it works in standalone mode. (Fixed in 2.8.5
   already.)

-  **Release:** Use lowercase names for source archives in PyPI uploads.
   (Fixed in 2.8.7 already.)

-  **Quality:** Fixed an issue where "assume yes" was not being passed
   for downloads in the commit hook.

-  **UI:** Improved wording for missing C compiler message.

-  **Debugging:** More clear verbose trace for dropped expressions.

-  **Debugging:** Output what module had extra changes during debug
   extra micro pass.

-  **Quality:** Manage more development tools (``clang-format``, etc.)
   via private pip space for better consistency and isolation.

-  **AI:** Enhanced pull request template with directions for AI-driven
   PRs.

-  **AI:** Added agent command ``create-mre`` to assist in creating a
   minimal reproduction example (**MRE**).

-  **User Manual:** Added documentation about redistribution
   requirements for Python 3.12-3.14.

-  **Quality:** Added ``--un-pushed`` argument to auto-format tool for
   checking only un-pushed changes.

-  **Scons:** Improved error message to point to Zig support if no C
   compiler is found.

-  **MonolithPy:** Follow rename of our Python fork to **MonolithPy** to
   avoid confusion with the **Nuitka** compiler project itself.

-  **Scons:** Prefer English output and warn user for missing English
   language pack with MSVC in case or outputs being made.

-  **UI:** When running non-interactively, print the default response
   that is assumed for user queries to stdout as well, so it becomes
   visible in the logs.

-  **UI:** Warn when using protected resources options without
   standalone/bundle mode enabled on **macOS**.

-  **Reports:** Sort DLLs and entry points in compilation reports by
   destination path for deterministic output.

-  **Quality:** Skip files with ``spell-checker: disable`` in
   ``codespell`` checks.

-  **Release:** Avoid compiling bytecode for inline copies that are not
   compatible with the running **Python** version during install.

-  **Visual Studio:** Ignored names in backticks and code blocks in ReST
   for spelling checks.

-  **Actions:** Ensured compilation reports are always recorded, even in
   case of errors, as they are most useful then.

-  **AI:** Added a workflow ``create-mre`` to assist in creating a
   Minimal Reproducible Example from a larger file triggering a Nuitka
   bug. This has guidance on avoiding standalone mode and instructions
   for reducing code to just produce a MRE that is really small.

-  **AI:** Added a workflow ``fix-module-not-found-error`` for solving
   simple ``ModuleNotFoundError`` at runtime errors.

-  **AI:** Added further strategies for Minimal Reproducible Example
   (MRE) reduction to the agent workflow.

-  **UI:** Reject input paths from standard library locations to prevent
   compiling files from there as main files.

Tests
=====

-  Added support for ``--all`` with ``--max-failures`` option to the
   test runner to stop after a specified number of failures, or just run
   all tests and output the failed tests in the end.

   Also the tests specified can be a glob pattern, to match multiple
   tests, not just a test name.

   Added examples to the help output of the runner to guide the usage of
   the developers.

-  Ignore multiline source code outputs of Python3.14 in tracebacks for
   output comparison, Nuitka won't do those.

-  Added test cases for poetry and distutils. Also verify that
   standalone mode works with ``--project`` for the supported build
   systems.

-  Made the distutils tests cases much more consistent.

-  **Watch:** Improved binary name detection from compilation reports
   for better mode support beyond standalone mode.

-  Allow downloading tools (like ``clang-format``) for all test cases.

-  Added options to enforce **Zig** or **Clang** usage for C compiling.

-  Suppress ``pip`` output when not running interactively to avoid test
   output differences.

-  Added ``nuitka.format`` and ``nuitka.package_config`` to
   self-compilation tests.

-  Added colorization to test comparison diffs if a tty is available.

-  Avoided using ``--nofollow-imports`` in tests as some Python flavors
   do not work with it when using ``--mode=standalone``.

Cleanups
========

-  Moved options to new ``nuitka.options`` package.

-  **Python3.14:** Fixed a type mismatch warning seen with **MSVC**.
   (Fixed in 2.8.9 already.)

-  Massive amounts of spelling cleanups. Correct spelling is more and
   more places allows identification of bugs more immediately, therefore
   these are very worthwhile.

-  Code cleanup and style improvements in ``Errors`` and
   ``OutputDirectories`` modules.

-  Replaced usages of ``os.environ.get`` with ``os.getenv`` for
   consistency and denser code.

-  Moved **MSVC** re-dist detection to ``DllDependenciesWin32``.

-  **Release:** Don't install ``zstandard`` by default anymore.

-  **UI:** Tone down complaint about checksum mismatches.

-  Static source files are now provided by Nuitka directly.

-  Renamed C function ``modulecode_`` to ``module_code_`` for
   consistency.

Summary
=======

This release is finally a break-through for scalability. We will
continue the push for scalability in the next release as well, but with
more of a focus on the C compilation step, to generate C code that is
easier for the backend compiler.

Also, this release finally addresses many usability problems. The
non-deployment hooks for imports not found, that were actively excluded,
are one such thing. The start of ``--project`` enables far easier
adoption of Nuitka for existing projects.

Other huge improvements are related to generics, they are now much
better support, closing gaps in the Python3.12 support.

The onefile DLL mode as used on Windows is finally perfect and should
have no issues anymore, while enabling big future improvements.

Unfortunately 3.14 support is not yet ready and will have to be delayed
until the next release.

********************
 Nuitka Release 2.8
********************

This release adds a ton of new features and corrections.

Bug Fixes
=========

-  **Standalone**: For the "Python Build Standalone" flavor ensured that
   debug builds correctly recognize all their specific built-in modules,
   preventing potential errors. (Fixed in 2.7.2 already.)

-  **Linux**: Fixed a crash when attempting to modify the RPATH of
   statically linked executables (e.g., from ``imageio-ffmpeg``). (Fixed
   in 2.7.2 already.)

-  **Anaconda**: Updated ``PySide2`` support to correctly handle path
   changes in newer Conda packages and improved path normalization for
   robustness. (Fixed in 2.7.2 already.)

-  **macOS**: Corrected handling of ``QtWebKit`` framework resources.
   Previous special handling was removed as symlinking is now default,
   which also resolved an issue of file duplication. (Fixed in 2.7.2
   already.)

-  **Debugging**: Resolved an issue in debug builds where an incorrect
   assertion was done during the addition of distribution metadata.
   (Fixed in 2.7.1 already.)

-  **Module**: Corrected an issue preventing ``stubgen`` from
   functioning with Python versions earlier than 3.6. (Fixed in 2.7.1
   already.)

-  **UI**: Prevented **Nuitka** from crashing when ``--include-module``
   was used with a built-in module. (Fixed in 2.7.1 already.)

-  **Module**: Addressed a compatibility issue where the ``code`` mode
   for the constants blob failed with the C++ fallback. This fallback is
   utilized on very old GCC versions (e.g., default on **CentOS7**),
   which are generally not recommended. (Fixed in 2.7.1 already.)

-  **Standalone**: Resolved an assertion error that could occur in
   certain Python setups due to extension module suffix ordering. The
   issue involved incorrect calculation of the derived module name when
   the wrong suffix was applied (e.g., using ``.so`` to derive a module
   name like ``gdbmmodule`` instead of just ``gdbm``). This was observed
   with Python 2 on **CentOS7** but could potentially affect other
   versions with unconventional extension module configurations. (Fixed
   in 2.7.1 already.)

-  **Python 3.12.0**: Corrected the usage of an internal structure
   identifier that is only available in Python 3.12.1 and later
   versions. (Fixed in 2.7.1 already.)

-  **Plugins**: Prevented crashes in Python setups where importing
   ``pkg_resources`` results in a ``PermissionError``. This typically
   occurs in broken installations, for instance, where some packages are
   installed with root privileges. (Fixed in 2.7.1 already.)

-  **macOS**: Implemented a workaround for data file names that
   previously could not be signed within app bundles. The attempt in
   release 2.7 to sign these files inadvertently caused a regression for
   cases involving illegal filenames. (Fixed in 2.7.1 already.)

-  **Python 2.6**: Addressed an issue where ``staticmethod`` objects
   lacked the ``__func__`` attribute. **Nuitka** now tracks the original
   function as a distinct value. (Fixed in 2.7.1 already.)

-  Corrected behavior for ``orderedset`` implementations that lack a
   ``union`` method, ensuring **Nuitka** does not attempt to use it.
   (Fixed in 2.7.1 already.)

-  **Python 2.6**: Ensured compatibility for setups where the
   ``_PyObject_GC_IS_TRACKED`` macro is unavailable. This macro is now
   used beyond assertions, necessitating support outside of debug mode.
   (Fixed in 2.7.1 already.)

-  **Python 2.6**: Resolved an issue caused by the absence of
   ``sys.version_info.releaselevel`` by utilizing a numeric index
   instead and adding a new helper function to access it. (Fixed in
   2.7.1 already.)

-  **Module**: Corrected the ``__compiled__.main`` value to accurately
   reflects the package in which a module is loaded, this was not the
   case for Python versions prior to 3.12. (Fixed in 2.7.1 already.)

-  **Plugins**: Further improved the ``dill-compat`` plugin by
   preventing assertions related to empty annotations and by removing
   hard-coded module names for greater flexibility. (Fixed in 2.7.1
   already.)

-  **Windows**: For onefile mode using DLL mode, ensure all necessary
   environment variables are correctly set for ``QtWebEngine``.
   Previously, default Qt paths could point incorrectly near the onefile
   binary. (Fixed in 2.7.3 already.)

-  **PySide6**: Fixed an issue with ``PySide6`` where slots defined in
   base classes might not be correctly handled, leading to them only
   working for the first class that used them. (Fixed in 2.7.3 already.)

-  **Plugins**: Enhanced Qt binding plugin support by checking for
   module presence without strictly requiring metadata. This improves
   compatibility with environments like Homebrew or ``uv`` where package
   metadata might be absent. (Fixed in 2.7.3 already.)

-  **macOS**: Ensured the ``apple`` target is specified during linking
   to prevent potential linker warnings about using an ``unknown``
   target in certain configurations. (Fixed in 2.7.3 already.)

-  **macOS**: Disabled the use of static ``libpython`` with ``pyenv``
   installations, as this configuration is currently broken. (Fixed in
   2.7.3 already.)

-  **macOS**: Improved error handling for the
   ``--macos-app-protected-resource`` option by catching cases where a
   description is not provided. (Fixed in 2.7.3 already.)

-  **Plugins**: Enhanced workarounds for ``PySide6``, now also covering
   single-shot timer callbacks. (Fixed in 2.7.4 already.)

-  **Plugins**: Ensured that the Qt binding module is included when
   using accelerated mode with Qt bindings. (Fixed in 2.7.4 already.)

-  **macOS**: Avoided signing through symlinks and minimized their use
   to prevent potential issues, especially during code signing of
   application bundles. (Fixed in 2.7.4 already.)

-  **Windows**: Implemented path shortening for paths used in onefile
   DLL mode to prevent issues with long or Unicode paths. This also
   benefits module mode. (Fixed in 2.7.4 already.)

-  **UI**: The options nanny plugin no longer uses a deprecated option
   for macOS app bundles, preventing potential warnings or issues.
   (Fixed in 2.7.4 already.)

-  **Plugins**: Ensured the correct macOS target architecture is used.
   This particularly useful for ``PySide2`` with universal CPython
   binaries, to prevent compile time crashes e.g. when cross-compiling
   for a different architecture. (Fixed in 2.7.4 already.)

-  **UI**: Fixed a crash that occurred on **macOS** if the ``ccache``
   download was rejected by the user. (Fixed in 2.7.4 already.)

-  **UI**: Improved the warning message related to macOS application
   icons for better clarity. (Added in 2.7.4 already.)

-  **Standalone**: Corrected an issue with QML plugins on **macOS** when
   using newer ``PySide6`` versions. (Fixed in 2.7.4 already.)

-  **Python 3.10+**: Fixed a memory leak where the matched value in
   pattern matching constructs was not being released. (Fixed in 2.7.4
   already.)

-  **Python3**: Fixed an issue where exception exits for larger
   ``range`` objects, which are not optimized away, were not correctly
   annotated by the compiler. (Fixed in 2.7.4 already.)

-  **Windows**: Corrected an issue with the automatic use of icons for
   ``PySide6`` applications on non-Windows if Windows icon options were
   used. (Fixed in 2.7.4 already.)

-  **Onefile**: When using DLL mode there was a load error for the DLL
   with MSVC 14.2 or earlier, but older MSVC is to be supported. (Fixed
   in 2.7.5 already.)

-  **Onefile**: Fix, the splash screen was showing in DLL mode twice or
   more; these extra copies couldn't be stopped. (Fixed in 2.7.5
   already.)

-  **Standalone**: Fixed an issue where data files were no longer
   checked for conflicts with included DLLs. The order of data file and
   DLL copying was restored, and macOS app signing was made a separate
   step to remove the order dependency. (Fixed in 2.7.6 already.)

-  **macOS**: Corrected our workaround using symlinks for files that
   cannot be signed. When ``--output-directory`` was used, as it made
   incorrect assumptions about the ``dist`` folder path. (Fixed in 2.7.6
   already.)

-  **UI**: Prevented checks on onefile target specifications when not
   actually compiling in onefile mode, e.g. on macOS with
   ``--mode=app``. (Fixed in 2.7.6 already.)

-  **UI**: Improved error messages for data directory options by include
   the relevant part in the output. (Fixed in 2.7.6 already.)

-  **Plugins**: Suppressed ``UserWarning`` messages from the
   ``pkg_resources`` module during compilation. (Fixed in 2.7.6
   already.)

-  **Python3.11+**: Fixed an issue where descriptors for compiled
   methods were incorrectly exposed for Python 3.11 and 3.12. (Fixed in
   2.7.7 already.)

-  **Plugins**: Avoided loading modules when checking for data file
   existence. This prevents unnecessary module loading and potential
   crashes in broken installations. (Fixed in 2.7.9 already.)

-  **Plugins**: The ``global_change_function`` anti-bloat feature now
   operates on what should be the qualified names (``__qualname__``)
   instead of just function names, preventing incorrect replacements of
   methods with the same name in different classes. (Fixed in 2.7.9
   already.)

-  **Onefile**: The ``containing_dir`` attribute of the ``__compiled__``
   object was regressed in DLL mode on **Windows**, pointing to the
   temporary DLL directory instead of the directory containing the
   onefile binary. (Fixed in 2.7.10 already, note that the solution in
   2.7.9 had a regression.)

-  **Compatibility**: Fixed a crash that occurred when an import
   attempted to go outside its package boundaries. (Fixed in 2.7.11
   already.)

-  **macOS**: Ignored a warning from ``codesign`` when using self-signed
   certificates. (Fixed in 2.7.11 already.)

-  **Onefile**: Fixed an issue in DLL mode where environment variables
   from other onefile processes (related to temporary paths and process
   IDs) were not being ignored, which could lead to conflicts. (Fixed in
   2.7.12 already.)

-  **Compatibility**: Fixed a potential crash that could occur when
   processing an empty code body. (Fixed in 2.7.13 already.)

-  **Plugins**: Ensured that DLL directories created by plugins could be
   at the top level when necessary, improving flexibility. (Fixed in
   2.7.13 already.)

-  **Onefile**: On **Windows**, corrected an issue in DLL mode where
   ``original_argv0`` was ``None``; it is now properly set. (Fixed in
   2.7.13 already.)

-  **macOS**: Avoided a warning that appeared on newer macOS versions.
   (Fixed in 2.7.13 already.)

-  **macOS**: Allowed another DLL to be missing for ``PySide6`` to
   support more setups. (Fixed in 2.7.13 already.)

-  **Standalone**: Corrected the existing import workaround for Python
   3.12 that was incorrectly renaming existing modules of matching names
   into sub-modules of the currently imported module. (Fixed in 2.7.14
   already.)

-  **Standalone**: On **Windows**, ensured that the DLL search path
   correctly uses the proper DLL directory. (Fixed in 2.7.14 already.)

-  **Python 3.5+**: Fixed a memory leak where the called object could be
   leaked in calls with keyword arguments following a star dict
   argument. (Fixed in 2.7.14 already.)

-  **Python 3.13**: Fixed an issue where ``PyState_FindModule`` was not
   working correctly with extension modules due to sub-interpreter
   changes. (Fixed in 2.7.14 already.)

-  **Onefile**: Corrected an issue where the process ID (PID) was not
   set in a timely manner, which could affect onefile operations. (Fixed
   in 2.7.14 already.)

-  **Compatibility**: Fixed a crash that could occur when a function
   with both a star-list argument and keyword-only arguments was called
   without any arguments. (Fixed in 2.7.16 already.)

-  **Standalone**: Corrected an issue where distribution names were not
   checked case-insensitively, which could lead to metadata not being
   included. (Fixed in 2.7.16 already.)

-  **Linux**: Avoid using full zlib with extern declarations but instead
   only the CRC32 functions we need. Otherwise conflicts with OS headers
   could occur.

-  **Standalone**: Fixed an issue where scanning for standard library
   dependencies was unnecessarily performed.

-  **Plugins**: Made the runtime query code robust against modules that
   in stdout during import

   This affected at least ``toga`` giving some warnings on Windows with
   mere stdout prints. We now have a marker for the start of our output
   that we look for and safely ignore them.

-  **Windows**: Do not attempt to attach to the console when running in
   DLL mode. For onefile with DLL mode, this was unnecessary as the
   bootstrap already handles it, and for pure DLL mode, it is not
   desired.

-  **Onefile**: Removed unnecessary parent process monitoring in onefile
   mode, as there is no child process launched.

-  **Anaconda**: Determine version and project name for conda packages
   more reliably

   It seems Anaconda is giving variables in package metadata and often
   no project name, so we derive it from the conda files and its meta
   data in those cases.

-  **macOS**: Make sure the SSL certificates are found when downloading
   on macOS, ensuring successful downloads.

-  **Windows**: Fixed an issue where console mode ``attach`` was not
   working in onefile DLL mode.

-  **Scons**: Fixed an issue where ``pragma`` was used with older
   ``gcc`` ``gcc`` can give warnings about them. This fixes building on
   older OSes with the system gcc.

-  **Compatibility**: Fix, need to avoid using filenames with more than
   250 chars for long module names.

   -  For cache files, const files, and C files, we need to make sure,
      we don't exceed the 255 char limits per path element that
      literally every OS has.

   -  Also enhanced the check code for legal paths to cover this, so
      user options are covered from this errors too.

   -  Moved file hashing to file operations where it makes more sense to
      allow module names to use hashing to provide a legal filename to
      refer to themselves.

-  **Compatibility**: Fixed an issue where walking included compiled
   packages through the Nuitka loader could produce incorrect names in
   some cases.

-  **Windows**: Fixed wrong calls made when checking ``stderr``
   properties during launch if it was ``None``.

-  **Debugging**: Fixed an issue where the segfault non-deployment
   disable itself before doing anything else.

-  **Plugins**: Fix, the warning to choose a GUI plugin for
   ``matplotlib`` was given with ``tk-inter`` plugin enabled still,
   which is of course not appropriate.

-  **Distutils**: Fix, do not recreate the build folder with a
   ``.gitignore`` file.

   We were re-creating it as soon as we looked at what it would be, now
   it's created only when asking for that to happen.

-  **No-GIL**: Addressed compile errors for the free-threaded dictionary
   implementation that were introduced by necessary hot-fixes in the
   version 2.7.

-  **Compatibility**: Fixed handling of generic classes and generic type
   declarations in Python 3.12.

-  **macOS**: Fixed an issue where entitlements were not properly
   provided for code signing.

-  **Onefile**: Fixed delayed shutdown for terminal applications in
   onefile DLL mode.

   Was waiting for non-used child processes, which don't exist and then
   the timeout for that operation, which is always happening on CTRL-C
   or terminal shutdown.

-  Python3.13: Fix, seems interpreter frames with None code objects
   exist and need to be handled as well.

-  **Standalone**: Fix, need to allow for ``setuptools`` package to be
   user provided.

-  **Windows**: Avoided using non-encodable dist and build folder names.

   Some paths don't become short, but still be non-encodable from the
   file system for tools. In these cases, temporary filenames are used
   to avoid errors from C compilers and other tools.

-  Python3.13: Fix, ignore stdlib ``cgi`` module that might be left over
   from previous installs

   The module was removed during development, and if you install over an
   old alpha version of 3.13 a newer Python, Nuitka would crash on it.

-  **macOS**: Allowed the ``lib`` folder for the Python Build Standalone
   flavor, improving compatibility.

-  **macOS**: Allowed libraries for ``rpath`` resolution to be found in
   all Homebrew folders and not just ``lib``.

-  **Onefile**: Need to allow ``..`` in paths to allow outside
   installation paths.

Package Support
===============

-  **Standalone**: Introduced support for the ``nicegui`` package.
   (Added in 2.7.1 already.)

-  **Standalone**: Extended support to include ``xgboost.core`` on
   **macOS**. (Added in 2.7.1 already.)

-  **Standalone**: Added needed data files for ``ursina`` package.
   (Added in 2.7.1 already.)

-  **Standalone**: Added support for newer versions of the ``pydantic``
   package. (Added in 2.7.4 already.)

-  **Standalone**: Extended ``libonnxruntime`` support to **macOS**,
   enabling its use in compiled applications on this platform. (Added in
   2.7.4 already.)

-  **Standalone**: Added necessary data files for the ``pygameextra``
   package. (Added in 2.7.4 already.)

-  **Standalone**: Included GL backends for the ``arcade`` package.
   (Added in 2.7.4 already.)

-  **Standalone**: Added more data directories for the ``ursina`` and
   ``panda3d`` packages, improving their out-of-the-box compatibility.
   (Added in 2.7.4 already.)

-  **Standalone**: Added support for newer ``skimage`` package. (Added
   in 2.7.5 already.)

-  **Standalone**: Added support for the ``PyTaskbar`` package. (Added
   in 2.7.6 already.)

-  **macOS**: Added ``tk-inter`` support for Python 3.13 with official
   CPython builds, which now use framework files for Tcl/Tk. (Added in
   2.7.6 already.)

-  **Standalone**: Added support for the ``paddlex`` package. (Added in
   2.7.6 already.)

-  **Standalone**: Added support for the ``jinxed`` package, which
   dynamically loads terminal information. (Added in 2.7.6 already.)

-  **Windows**: Added support for the ``ansicon`` package by including a
   missing DLL. (Added in 2.7.6 already.)

-  **macOS**: Enhanced configuration for the ``pypylon`` package,
   however, it's not sufficient. (Added in 2.7.6 already.)

-  **Standalone**: Added support for newer ``numpy`` versions. (Added in
   2.7.7 already.)

-  **Standalone**: Added support for older ``vtk`` package. (Added in
   2.7.8 already.)

-  **Standalone**: Added support for newer ``certifi`` versions that use
   ``importlib.resources``. (Added in 2.7.9 already.)

-  **Standalone:** Added support for the ``reportlab.graphics.barcode``
   module. (Added in 2.7.9 already.)

-  **Standalone**: Added support for newer versions of the
   ``transformers`` package. (Added in 2.7.11 already.)

-  **Standalone**: Added support for newer versions of the ``sklearn``
   package. (Added in 2.7.12 already.)

-  **Standalone**: Added support for newer versions of the ``scipy``
   package. (Added in 2.7.12 already.)

-  **Standalone**: Added support for older versions of the ``cv2``
   package (specifically version 4.4). (Added in 2.7.12 already.)

-  **Standalone**: Added initial support for the ``vllm`` package.
   (Added in 2.7.12 already.)

-  **Standalone**: Ensured all necessary DLLs for the ``pygame`` package
   are included. (Added in 2.7.12 already.)

-  **Standalone**: Added support for newer versions of the
   ``zaber_motion`` package. (Added in 2.7.13 already.)

-  **Standalone**: Added missing dependencies for the ``pymediainfo``
   package. (Added in 2.7.13 already.)

-  **Standalone**: Added support for newer versions of the ``sklearn``
   package by including a missing dependency. (Added in 2.7.13 already.)

-  **Standalone**: Added support for newer versions of the ``toga``
   package. (Added in 2.7.14 already.)

-  **Standalone**: Added support for the ``wordninja-enhanced`` package.
   (Added in 2.7.14 already.)

-  **Standalone**: Added support for the ``Fast-SSIM`` package. (Added
   in 2.7.14 already.)

-  **Standalone**: Added a missing data file for the ``rfc3987_syntax``
   package. (Added in 2.7.14 already.)

-  **Standalone**: Added missing data files for the ``trimesh`` package.
   (Added in 2.7.15 already.)

-  **Standalone**: Added support for the ``gdsfactory``, ``klayout``,
   and ``kfactory`` packages. (Added in 2.7.15 already.)

-  **Standalone**: Added support for the ``vllm`` package. (Added in
   2.7.16 already.)

-  **Standalone**: Added support for newer versions of the
   ``tkinterweb`` package. (Added in 2.7.15 already.)

-  **Standalone**: Added support for newer versions of the
   ``cmsis_pack_manager`` package. (Added in 2.7.15 already.)

-  **Standalone**: Added missing data files for the ``idlelib`` package.
   (Added in 2.7.15 already.)

-  **Standalone**: Avoid including debug binary on non-Windows for Qt
   Webkit.

-  **Standalone**: Add dependencies for **pymediainfo** package.

-  **Standalone**: Added support for the ``winpty`` package.

-  **Standalone:** Added support for newer versions of the ``gi``
   package.

-  **Standalone:** Added support for newer versions of the ``litellm``
   package.

-  **Standalone**: Added support for the ``traits`` and ``pyface``
   packages.

-  **Standalone:** Added support for newer versions of the
   ``transformers`` package.

-  **Standalone**: Added data files for ``rasterio`` package.

-  **Standalone**: Added support for ``ortools`` package.

-  Standalone: Added support newer "vtk" package

New Features
============

-  **Python3.14**: Added experimental support for Python3.14, not
   recommended for use yet, as this is very fresh and might be missing a
   lot of fixes.

-  **Release**: Added an extra dependency group for the Nuitka
   build-backend, intended for use in ``pyproject.toml`` and other
   build-system dependencies. To use it depend in
   ``Nuitka[build-wheel]`` instead of Nuitka. (Added in 2.7.7 already.)

   For release we also added ``Nuitka[onefile]``,
   ``Nuitka[standalone]``, ``Nuitka[app]`` as extra dependency groups.
   If icon conversions are used, e.g.
   ``Nuitka[onefile,icon-conversion]`` adds the necessary packages for
   that. If you don't care about what's being pulled in ``Nuitka[all]``
   can be used, by default ``Nuitka`` only comes with the bare minimum
   needed and will inform about missing packages.

-  **macOS**: Added ``--macos-sign-keyring-filename`` and
   ``--macos-sign-keyring-password`` to automatically unlock a keyring
   for use during signing. This is very useful for CI where no UI prompt
   can be used.

-  **Windows**: Detect when ``input`` cannot be used due to no console
   or the console not providing proper standard input and produce a
   dialog for entry instead. Shells like ``cmd.exe`` execute inputs as
   commands entered when attaching to them. With this, the user is
   informed to make the input into the dialog instead. In case of no
   terminal, this just brings up the dialog for GUI mode.

-  **Plugins**: Introduced ``global_change_function`` to the anti-bloat
   engine, allowing function replacements across all sub-modules of a
   package at once. (Added in 2.7.6 already.)

-  **Reports**: For Python 3.13+, the compilation report now includes
   information on GIL usage. (Added in 2.7.7 already.)

-  **macOS**: Added an option to prevent an application from running in
   multiple instances. (Added in 2.7.7 already.)

-  **AIX**: Added support for this OS as well, now standalone and module
   mode work there too.

-  **Scons**: When C a compilation fails to due warnings in ``--debug``
   mode, recognize that and provide the proper extra options to use if
   you want to ignore that.

-  **Non-Deployment**: Added a non-deployment handler to catch modules

-  **Non-Deployment**: Added non-deployment handler to catch modules
   that error exit on import, while assumed to work perfectly.

   This will give people an indication that the ``numpy`` module is
   expected to work and that maybe just the newest version is not and we
   need to be told about it.

-  **Non-Deployment**: Added a non-deployment handler for
   ``DistributionNotFound`` exceptions in the main program, which now
   points the user to the necessary metadata options.

-  **UI**: Made ``--include-data-files-external`` the primary option for
   placing data files alongside the created program.

   This now works with standalone mode too, and is no longer onefile
   specific, the name should reflect that and people can now use it more
   broadly.

-  **Plugins**: Added support for multiple warnings of the same kind.
   The ``dill-compat`` plugin needs that as it supports multiple
   packages.

-  **Plugins**: Added detector for the ``dill-compat`` plugin that
   detects usages of ``dill``, ``cloudpickle`` and ``ray.cloudpickle``.

-  **Standalone**: Add support for including Visual Code runtime dlls on
   Windows.

   -  When MSVC (Visual Studio) is installed, we take the runtime DLLs
      from its folders. We cannot take the ones from the ``redist``
      packages installed to system folders for license reasons.

   -  Gives a warning when these DLLs would be needed, but were not
      found.

   -  We might want to add an option later to exclude them again, for
      size purposes, but correctness out of the box is more important
      for now.

-  **UI**: Make sure the distribution name is correct for
   ``--include-distribution-metadata`` option values.

-  **Plugins**: Added support for configuring re-compilation of
   extension modules from their source code.

   -  When we have both Python code and an extension module, we only had
      a global option available on the command line.

   -  This adds ``--recompile-extension-modules`` for more fine grained
      choices as it allows to specify names and patterns.

   -  For ``zmq``, we need to enforce it to never be compiled, as it
      checks if it is compiled with Cython at runtime, so re-compilation
      is never possible.

-  **Reports**: Include environment flags for C compiler and linker
   picked up for the compilation. Sometimes these cause compilation
   errors that and this will reveal there presence.

Optimization
============

-  Enhanced detection of ``raise`` statements that use compile-time
   constant values which are not actual exception instances.

   This improvement prevents **Nuitka** from crashing during code
   generation when encountering syntactically valid but semantically
   incorrect code, such as ``raise NotImplemented``. While such code is
   erroneous, it should not cause a compiler crash. (Added in 2.7.1
   already.)

-  With unknown locals dictionary variables trust very hard values there
   too.

   -  With this using hard import names also optimize inside of classes.
   -  This makes ``gcloud`` metadata work, which previously wasn't
      resolved in their code.

-  **macOS**: Enhanced ``PySide2`` support by removing the general
   requirement for onefile mode. Onefile mode is now only enforced for
   ``QtWebEngine`` due to its specific stability issues when not bundled
   this way. (Added in 2.7.4 already.)

-  **Scons**: Added support for C23 embedding of the constants blob with
   ClangCL, avoiding the use of resources. Since the onefile bootstrap
   does not yet honor this for its payload, this feature is not yet
   complete but could help with size limitations in the future.

-  **Plugins**: Overhauled the UPX plugin.

   Use better compression than before, hint the user at disabling
   onefile compression where applicable to avoid double compression.
   Output warnings for files that are not considered compressible. Check
   for ``upx`` binary sooner.

-  **Scons**: Avoid compiling ``hacl`` code for macOS where it's not
   needed.

Anti-Bloat
==========

-  Improved handling of the ``astropy`` package by implementing global
   replacements instead of per-module ones. Similar global handling has
   also been applied to ``IPython`` to reduce overhead. (Added in 2.7.1
   already.)

-  Avoid ``docutils`` usage in the ``markdown2`` package. (Added in
   2.7.1 already.)

-  Reduced compiled size by avoiding the use of "docutils" within the
   ``markdown2`` package. (Added in 2.7.1 already.)

-  Avoid including the testing framework from the ``langsmith`` package.
   (Added in 2.7.6 already.)

-  Avoid including ``setuptools`` from ``jax.version``. (Added in 2.7.6
   already.)

-  Avoid including ``unittest`` from the ``reportlab`` package. (Added
   in 2.7.6 already.)

-  Avoid including ``IPython`` for the ``keras`` package using a more
   global approach. (Added in 2.7.11 already.)

-  Avoid including the ``triton`` package when compiling
   ``transformers``. (Added in 2.7.11 already.)

-  Avoid a bloat warning for an optional import in the ``seaborn``
   package. (Added in 2.7.13 already.)

-  Avoid compiling generated ``google.protobuf.*_pb2`` files. (Added in
   2.7.7 already.)

-  Avoid including ``triton`` and ``setuptools`` when using the
   ``xformers`` package. (Added in 2.7.16 already.)

-  Refined ``dask`` support to not remove ``pandas.testing`` when
   ``pytest`` usage is allowed. (Added in 2.7.16 already.)

-  Avoid compiling the ``tensorflow`` module that is very slow and
   contains generated code.

-  Avoid using ``setuptools`` in ``cupy`` package.

-  Avoid false bloat warning in ``seadoc`` package.

-  Avoid using ``dask`` in ``sklearn`` package.

-  Avoid using ``cupy.testing`` in the ``cupy`` package.

-  Avoid using ``IPython`` in the ``roboflow`` package.

-  Avoid including ``ray`` for the ``vllm`` package.

-  Avoid using ``dill`` in the ``torch`` package.

Organizational
==============

-  **UI**: Remove obsolete options to control the compilation mode from
   help output. We are keeping them only to not break existing
   workflows, but ``--mode=...`` should be used now, and these options
   will start triggering warnings soon.

-  **Python3.13.4**: Reject broken CPython official release for Windows.

   The link library included is not the one needed for GIL, and as such
   it breaks Nuitka heavily and must be errored out on, all smaller or
   larger micro versions work, but this one does not.

-  **Release**: Do not use Nuitka 2.7.9 as it broke data file access via
   ``__file__`` in onefile mode on Windows. This is a brown paper bag
   release, with 2.7.10 containing only the fix for that. Sorry for the
   inconvenience.

-  **Release**: Ensured proper handling of newer ``setuptools`` versions
   during Nuitka installation. (Fixed in 2.7.4 already.)

-  **UI**: Sort ``--list-distribution-metadata`` output and remove
   duplicates. (Changed in 2.7.8 already.)

-  **Visual Code**: Added a Python 2.6 configuration for Win32 to aid in
   comparisons and legacy testing.

-  **UI**: Now lists available Qt plugin families if
   ``--include-qt-plugin`` cannot find one.

-  **UI**: Warn about compiling a file named ``__main__.py`` which
   should be avoided, instead you should specify the package directory
   in that case.

   -  **UI**: Make it an error to compile a file named ``__init__.py``
      for standalone mode.

-  **Debugging**: The ``--edit`` option now correctly finds files even
   when using long, non-shortened temporary file paths.

-  **Debugging**: The ``pyside6`` plugin now enforces
   ``--no-debug-immortal-assumptions`` when ``--debug`` is on because
   PySide6 violates these and we don't need Nuitka to check for that
   then as it will abort when it finds them.

-  **Quality**: Avoid writing auto-formatted files with same contents

   -  That avoids stirring up tools that listen to changes.
   -  For example the Nuitka website auto-builder otherwise rebuilt per
      release post on docs update.

-  **Quality**: Use latest version of ``deepdiff``.

-  **Quality**: Added autoformat for JSON files.

-  **Release**: The man pages were using outdated options and had no
   example for standalone or app modes. Also the actual options were no
   longer included.

-  **GitHub**: Use the ``--mode`` options in the issue template as well.

-  **GitHub**: Enhanced wordings for bug report template to give more
   directions and more space for excellent reports to be made.

-  **GitHub**: The bug report template now requests the output of our
   package metadata listing tool, as it provides more insight into how
   Nuitka perceives the environment.

-  **Debugging**: Re-enabled important warnings for Clang, which had
   unnoticed for a long time and prevented a few things from being
   recognized.

-  **Debugging**: Support arbitrary debuggers through
   `--debugger-choice`.

      Support arbitrary debuggers for use in the ``--debugger`` mode, if
      you specify all of their command line you can do anything there.

      Also added predefined ``valgrind-memcheck`` mode for memory
      checker tool of Valgrind to be used.

-  **UI**: Added rich as a progress bar that can be used. Since it's
   available via pip, it can likely be found and requires no inline
   copy. Added colors and similar behavior for ``tqdm`` as well.

-  **UI**: Remove obsolete warning for Linux with ``upx`` plugin.

   We don't use ``appimage`` anymore for a while now, so its constraints
   no longer apply.

-  **UI:** Add warnings for module specific options too. The logic to
   not warn on GitHub Actions was inverted, this restores warnings for
   normal users.

-  **UI**: Output the module name in question for ``options-nanny``
   plugin and parameter warnings.

-  **UI**: When a forbidden import comes from an implicit import, report
   it properly.

   Sometimes ``.pyi`` files from extension modules cause an import, but
   it was not clear which one; now it will indicate the module causing
   it.

-  **UI**: More clear error message in case a Python for scons was not
   found.

-  **Actions**: Cover debug mode compilation at least once.

-  **Quality**: Resolve paths from all OSes in ``--edit``. Sometime I
   want to look at a file on a different OS, and there is no need to
   enforce being on the same one for path resolution to work.

-  **Actions**: Updated to a newer Ubuntu version for testing, as to get
   ``clang-format`` installed anymore.

-  **Debugging:** Allow for C stack output in signal handlers, this is
   most useful when doing the non-deployment handler that catches them
   to know where they came from more precisely.

-  **UI**: Show no-GIL in output of Python flavor in compilation if
   relevant.

-  **License:** Changed the license of remaining project files to
   **AGPLv3** granting an exception for created binaries much like gcc
   does. As a result, going forward we need everybody to sign a CLA that
   allows re-licensing.

Tests
=====

-  Removed Azure CI configuration, as testing has been fully migrated to
   GitHub Actions. (Changed in 2.7.9 already.)

-  Improved test robustness against short paths for package-containing
   directories. (Added in 2.7.4 already.)

-  Prevented test failures caused by rejected download prompts during
   test execution, making CI more stable. (Added in 2.7.4 already.)

-  Refactored common testing code to avoid using ``doctests``,
   preventing warnings in specific standalone mode test scenarios
   related to reference counting. (Added in 2.7.4 already.)

-  Tests: Cover the memory leaking call re-formulation with a reference
   count test.

Cleanups
========

-  **Plugins**: Improved ``pkg_resources`` integration by using the
   ``__loader__`` attribute of the registering module for loader type
   registration, avoiding modification of the global ``builtins``
   dictionary. (Fixed in 2.7.2 already.)

-  Improved the logging mechanism for module search scans. It is now
   possible to enable tracing for individual ``locateModule`` calls,
   significantly enhancing readability and aiding debugging efforts.

-  **Scons**: Refactored architecture specific options into dedicated
   functions to improve code clarity.

-  **Spelling**: Various spelling and wording cleanups.

   -  Avoid using ``#ifdef`` in C code templates, and let's just avoid
      it generally.

   -  Added missing slot function names to the ignored word list.

   -  Renamed variables related to slots to be more verbose and proper
      spelling as a result, as that's for better understanding of their
      use anyway.

-  **Scons**: Specify versions supported for Scons by excluding the ones
   that are not, rather than manually maintaining a list. This adds
   automatic support for Python 3.14.

-  **Plugins**: Removed a useless call to ``intern`` as it did not have
   thought it does.

-  Attach copyright during code generation for code specializations

   -  This also enhances the formatting for almost all files by making
      leading and trailing new lines more consistent.
   -  One C file turns out unused and was removed as a left over from a
      previous refactoring.

Summary
=======

This release was supposed to focus on scalability, but that didn't
happen **again** due to a variety of important issues coming up as well
as a created downtime after high private difficulties after a planned
surgery. However, the upcoming release will have it finally.

The onefile DLL mode as used on Windows has driven a lot of need for
corrections, some of which are only in the final release, and this is
probably the first time it should be usable for everything.

For compatibility, working with the popular (yet - not yes recommended
**UV-Python**), **Windows** UI fixes for temporary onefile and **macOS**
improvements, as well as improved **Android** support are excellent.

The next release of Nuitka however will have to focus on scalability and
maintenance only. But as usual, not sure if it can happen.

********************
 Nuitka Release 2.7
********************

This release adds a ton of new features and corrections.

Bug Fixes
=========

-  **macOS:** Correctly recognize self-dependencies of DLLs that include
   an architecture suffix on ``x86_64``. (Fixed in 2.6.1 already.)

-  **Standalone:** Resolved an issue where ``.pyi`` files associated
   with versioned extension module filenames were not detected. (Fixed
   in 2.6.1 already.)

-  **Standalone:** Fixed ``.pyi`` file parsing failures caused by
   single-line triple quotes. (Fixed in 2.6.1 already.)

-  **Standalone:** Corrected the ``__spec__.origin`` path for packages
   where ``__init__`` is an extension module.

   While this primarily affected the module's ``repr`` string, code
   relying on ``origin`` for resource location could previously
   encounter errors. (Fixed in 2.6.1 already.)

-  **Multidist:** Ensured created binaries use the name they were
   launched with, rather than the path of the actual binary file.

   This allows entry points invoked via ``subprocess`` with different
   process names to function correctly from a single binary
   distribution. (Fixed in 2.6.1 already.)

-  **Windows:** Fixed unusable ``sys.stdin`` when attaching to a console
   (``--windows-console-mode=attach``) without an active terminal, which
   previously led to errors when forking processes. (Fixed in 2.6.1
   already.)

-  **Modules:** Prevented crashes in module mode when encountering
   potentially optimizable ``importlib`` distribution calls that are
   non-optimizable in this mode. (Fixed in 2.6.1 already.)

-  **Python3:** Resolved errors with newer ``setuptools`` versions
   caused by namespace packages not providing a ``path_finder``. (Fixed
   in 2.6.1 already.)

-  **Windows:** Removed a UTF-8 comment from a C header file that could
   prevent MSVC from compiling correctly in certain system locales.
   (Fixed in 2.6.2 already.)

-  **Standalone:** Ensured that user-inhibited data files have their
   associated tags cleared to prevent confusion in plugins. (Fixed in
   2.6.2 already.)

-  **Standalone:** Corrected ``pkgutil.iter_modules`` to prevent
   incomplete module listings.

   Previously, if a package directory existed, Python's file finder
   could interfere, yielding incomplete results that excluded compiled
   modules. (Fixed in 2.6.2 already.)

-  **Windows:** Addressed a C compiler warning related to onefile
   compression on 32-bit Windows during bootstrap compilation.

-  **Python3.12+:** Resolved a ``SystemError`` when accessing the
   ``module`` attribute of ``type`` variables.

-  **Metadata:** Handled cases where reading record data from
   distribution files might fail because the files do not always exist.
   (Fixed in 2.6.3 already.)

-  **Compatibility:** Fixed dependency resolution for shared libraries
   that are symbolic links on non-Windows platforms.

   Resolution failed if dependencies originated from the symlink target
   and that target was not in the system library path or nearby as
   another symlink. (Fixed in 2.6.3 already.)

-  **Standalone:** Prevented the use of ``msvcp140.dll`` from
   ``PySide6`` (specifically ``shiboken6``) by other packages to avoid
   potential compatibility crashes. (Fixed in 2.6.3 already.)

-  **Standalone:** Fixed ``.pyi`` file parsing failures caused by
   comments appearing after ``import`` statements. (Fixed in 2.6.3
   already.)

-  **UI:** Corrected the output of DLL and EXE listings, which no longer
   provided the correct sub-folder information. (Fixed in 2.6.3
   already.)

-  **macOS:** Restored the attachment of icons to application bundles.
   (Fixed in 2.6.3 already.)

-  **Onefile:** Resolved a C compiler warning on 32-bit Windows related
   to missing type conversion for the decompression buffer size. (Fixed
   in 2.6.3 already.)

-  **Python3.12+:** Ensured type aliases have a usable ``module``
   attribute containing the correct module name. (Fixed in 2.6.3
   already.)

-  **Python3.12+:** Improved compatibility for type alias values.

   Corrected the creation process for compound type aliases, resolving
   errors in libraries like ``pydantic`` when used in schemas. (Fixed in
   2.6.5 already.)

-  **Python3.12+:** Implemented a workaround for extension modules
   failing to set the correct package context, which previously caused
   significant compatibility issues (e.g., namespace collisions).

   This was particularly problematic when static libpython was
   unavailable (common on Windows and official macOS CPython). The
   workaround involves saving/restoring the module context and
   correcting potentially wrongly named sub-modules created during
   extension module loading.

   This improves compatibility for packages like ``PySide6QtAds``,
   ``onnx``, ``mediapipe``, ``paddleocr``, and newer ``scipy`` versions,
   which were previously affected. (Fixed in 2.6.6 already.)

-  **Plugins:** Prevented a crash in the Nuitka Package Configuration
   helper function ``get_data`` when falling back to ``pkgutil`` for
   data files not found naively. (Fixed in 2.6.6 already.)

-  **Standalone:** Corrected the rpath value used for finding dependent
   DLLs in sub-folders on non-Windows platforms.

   It previously excluded the DLL's own folder (``$ORIGIN``), sometimes
   preventing DLLs from loading. (Fixed in 2.6.7 already.)

-  **Standalone:** Preserved existing ``$ORIGIN``-relative rpaths in
   DLLs on Linux.

   Some PyPI packages rely on these existing paths to reference content
   in other packages; replacing them previously broke these setups.
   (Fixed in 2.6.7 already.)

-  **Standalone:** Now treats shared library dependencies specified with
   paths as implicit rpaths.

   This fixes builds using Python distributions like **Python Build
   Standalone** (installed by ``uv``), which may have an
   ``$ORIGIN``-relative ``libpython`` dependency that needs to be
   respected. (Fixed in 2.6.7 already.)

-  **Python3:** Ensured generators preserve external exceptions and
   restore their own upon resuming.

   This fixes issues where generators used as context managers, handling
   an exception via ``yield``, could prevent an outer ``with`` statement
   from correctly re-raising its own exception. (Fixed in 2.6.7
   already.)

-  **Android:** Removed the Termux ``rpath`` value pointing into its
   installation from standalone builds.

   While ineffective after APK packaging due to Android security, this
   value should not have been present. (Fixed in 2.6.7 already.)

-  **Python Build Standalone:** Added the rpath to ``libpython`` by
   default in all modes for **Python Build Standalone** distributions.

   This resolves issues with uninstalled ``libpython`` on **Linux**.
   (Fixed in 2.6.8 already.)

-  **Standalone:** Resolved incompatibility with older Linux
   distributions caused by using newer ``patchelf`` options introduced
   in 2.6.8's rpath changes. (Fixed in 2.6.9 already.)

-  **Python3.9:** Fixed errors in the ``spacy`` plugin when using older
   ``importlib.metadata`` versions. (Fixed in 2.6.8 already.)

-  **Standalone:** Prevented ``requests`` package imports from being
   incorrectly treated as sub-packages. (Fixed in 2.6.8 already.)

-  **Distutils on macOS:** Improved integration for scanned extension
   modules where determining the correct architecture can be difficult.
   (Fixed in 2.6.8 already.)

-  **Windows:** Defined ``dotnet`` as a dependency to ensure all UI
   features requiring it are properly enabled.

-  **Scons:** Ensured the correct ``link.exe`` executable is used for
   the MSVC backend, avoiding potential conflicts with linkers added to
   the ``PATH`` (e.g., by ``git``). (Fixed in 2.6.9 already.)

-  **Scons:** Avoided using ``config.txt`` with ``clcache`` when using
   MSVC.

   This prevents potential race conditions during the first use where
   multiple ``clcache`` threads might attempt to create the file
   simultaneously. (Fixed in 2.6.9 already.)

-  **Standalone:** Ensured extension modules are loaded during the
   ``create_module`` phase of the Nuitka loader for better
   compatibility.

   Loading them later during ``exec_module`` caused issues with some
   extension modules, such as those created by ``mypy`` (used in
   ``black``).

-  **Python3.13:** Corrected the workaround for extension module package
   context issues, resolving errors that occurred when the module and
   package names were identical.

-  **Module:** Prevented stub generation attempts for namespace
   packages, which previously resulted in warnings as there is no source
   code to process.

-  **Debian:** Ensured consistent casing for the installer name used in
   Debian package metadata.

-  **Poetry:** Updated detection logic for newer ``poetry`` versions to
   handle changes in installer name casing, which could previously
   impact system DLL usage determination.

-  **Module:** Improved stub generation (``stubgen``) for generics,
   handling of missing ``typing`` imports, and other cases.

-  **Plugins:** Fixed potential corruption and crashes in the
   ``dill-compat`` plugin when handling functions with keyword defaults.

-  **Standalone:** Added support for newer ``py-cpuinfo`` versions on
   non-Windows platforms.

-  **Accelerated:** Prevented Nuitka's ``sys.path_hook`` from overriding
   standard Python path loader hooks, as it doesn't yet support all
   their functionalities.

-  **Python3.12.7+:** Set additional unicode immortal attributes
   (including for non-attributes) to prevent triggering Python core
   assertions when enabled.

-  **Compatibility:** Ensured errors are properly fetched during class
   variable lookups.

   Previously, an error exit could occur without an exception being set,
   leading to crashes when attempting to attach tracebacks.

-  **Python3.13:** Adapted dictionary value creation and copying to
   follow internal layout changes, preventing potential crashes and
   corruption caused by using obsolete Python 3.11/3.12 code.

-  **Scons:** Corrected the default LTO module count calculation to
   refer to the number of compiled modules.

-  **Package:** Ensured namespace parent modules are included in
   compiled packages.

   These were previously missed due to the removal of reliance on
   ``--include-package`` for delayed namespace package handling.

-  **macOS:** Ensured data files included in application bundles are
   also signed.

-  **Windows:** Applied short path conversion to the directory part of
   ``sys.argv[0]`` as well.

   This prevents issues with tools called using this path that might not
   handle non-shortened (potentially unicode) paths correctly.

Package Support
===============

-  **Standalone:** Included necessary data files for the ``blib2to3``
   package. (Added in 2.6.1 already.)

-  **Standalone:** Added support for newer ``numba`` versions. (Added in
   2.6.2 already.)

-  **Standalone:** Added support for newer ``huggingface_hub`` versions.
   (Added in 2.6.2 already.)

-  **Anti-Bloat:** Provided additional ``numpy.testing`` stubs required
   for proper execution of some ``sklearn`` modules. (Fixed in 2.6.2
   already.)

-  **Standalone:** Enhanced configuration for ``fontTools``. Avoided
   configuring hidden dependencies now detected by parsing provided
   Python files like ``.pyi`` files. (Fixed in 2.6.2 already.)

-  **Standalone:** Corrected plugin configuration for newer ``PySide6``
   ``sqldrivers`` on macOS. (Fixed in 2.6.3 already.)

-  **Python3.12+:** Introduced standalone support for ``mediapipe``,
   including a workaround for extension module sub-module creation
   issues. (Fixed in 2.6.3 already.)

-  **Python3.12+:** Introduced standalone support for ``onnx``,
   including a workaround for extension module sub-module creation
   issues. (Fixed in 2.6.3 already.)

-  **Standalone:** Added support for newer ``sqlglot`` versions. (Added
   in 2.6.5 already.)

-  **Standalone:** Included ``asset`` data files for the ``arcade``
   package. (Added in 2.6.5 already.)

-  **Standalone:** Added implicit dependencies for ``sqlalchemy.orm``.
   (Added in 2.6.5 already.)

-  **macOS:** Included additional frameworks required for PySide 6.8
   web-engine support. (Added in 2.6.5 already.)

-  **Standalone:** Enhanced ``cv2`` support to handle potentially Python
   minor version-specific config files by allowing optional data file
   discovery in plugins. (Added in 2.6.6 already.)

-  **Standalone:** Added support for the ``scipy`` sub-module loader
   mechanism.

   By treating it as a lazy loader, implicit dependencies within
   ``scipy`` are now correctly detected without requiring explicit
   configuration. (Added in 2.6.7 already.)

-  **Standalone:** Automatically include Django database engine modules.
   (Added in 2.6.7 already.)

-  **Homebrew:** Added ``tk-inter`` support for Python versions using
   **Tcl/Tk** version 9.

-  **Standalone:** Included a missing data file for the ``jenn``
   package.

-  **Standalone:** Added support for newer ``scipy.optimize._cobyla``
   versions. (Fixed in 2.6.8 already.)

-  **Anaconda:** Fixed issues with bare ``mkl`` usage (without
   ``numpy``).

-  **Standalone:** Included a missing data file for the ``cyclonedx``
   package.

-  **Compatibility:** Enabled pickling of local compiled functions using
   ``cloudpickle`` and ``ray.cloudpickle``.

-  **Standalone:** Added support for ``mitmproxy`` on macOS.

-  **Standalone:** Included necessary data files for ``python-docs`` and
   ``mne``.

-  **Standalone:** Added support for newer ``toga`` versions, requiring
   handling of its lazy loader.

-  **Standalone:** Introduced support for the ``black`` code formatter
   package.

-  **Standalone:** Included metadata when the ``travertino`` package is
   used.

-  **Standalone:** Significantly enhanced support for detecting
   dependencies derived from ``django`` settings.

-  **Standalone:** Added support for the ``duckdb`` package.

New Features
============

-  **DLL Mode:** Introduced a new experimental mode (``--mode=dll``) to
   create standalone DLL distributions.

   While functional for many cases, documentation is currently limited,
   and features like multiprocessing require further work involving
   interaction with the launching binary.

   This mode is intended to improve Windows GUI compatibility (tray
   icons, notifications) for onefile applications by utilizing an
   internal DLL structure.

-  **Windows:** Onefile mode now internally uses the new DLL mode by
   default, interacting with a DLL instead of an executable in temporary
   mode.

   Use ``--onefile-no-dll`` to revert to the previous behavior if issues
   arise.

-  **Windows:** Added support for dependency analysis on Windows ARM
   builds using ``pefile`` (as Dependency Walker lacks ARM support).

-  **Android:** Enabled module mode support when using Termux Python.
   (Added in 2.6.7 already.)

-  **Compatibility:** Added support for **Python Build Standalone**
   distributions (e.g., as downloaded by ``uv``).

   Note that static ``libpython`` is not supported with these
   distributions as the included static library is currently unusable.
   (Added in 2.6.7 already.)

-  **Windows:** Enabled taskbar grouping for compiled applications if
   product and company names are provided in the version information.
   (Added in 2.6.4 already.)

-  **Windows:** Automatically use icons provided via
   ``--windows-icon-from-ico`` for ``PySide6`` applications.

   This eliminates the need to separately provide the icon as a PNG
   file, avoiding duplication.

-  **Nuitka Package Configuration:** Allowed using values from
   ``constants`` and ``variable`` declarations within ``when``
   conditions where feasible.

-  **Reports:** Clearly indicate if an included package is "vendored"
   (e.g., packages bundled within ``setuptools``).

-  **Compatibility:** Added support for the ``safe_path`` (``-P``)
   Python flag, preventing the use of the current directory in module
   searches.

-  **Compatibility:** Added support for the ``dont_write_bytecode``
   (``-B``) Python flag, disabling the writing of ``.pyc`` files at
   runtime (primarily for debugging purposes, as compiled code doesn't
   generate them).

-  **UI:** Introduced a new experimental tool for scanning distribution
   metadata, producing output similar to ``pip list -v``. Intended for
   debugging metadata scan results.

-  **Plugins:** Enhanced the ``dill-compat`` plugin to transfer
   ``__annotations__`` and ``__qualname__``.

   Added an option to control whether the plugin should also handle
   ``cloudpickle`` and ``ray.cloudpickle``.

-  **AIX:** Implemented initial enhancements towards enabling Nuitka
   usage on AIX, although further work is required.

Optimization
============

-  Optimized finalizer handling in compiled generators, coroutines, and
   asyncgens by avoiding slower C API calls introduced in 2.6, restoring
   performance for these objects.

-  Implemented a more compact encoding for empty strings in data blobs.

   Instead of 2 bytes (unicode) + null terminator, a dedicated type
   indicator reduces this frequent value to a single byte.

Anti-Bloat
==========

-  Avoided including ``matplotlib`` when used by the ``tqdm`` package.
   (Added in 2.6.2 already.)

-  Avoided including ``matplotlib`` when used by the ``scipy`` package.
   (Added in 2.6.2 already.)

-  Avoided including ``cython`` when used by the ``fontTools`` package.
   (Added in 2.6.2 already.)

-  Avoided including ``sparse`` when used by the ``scipy`` package.
   (Added in 2.6.3 already.)

-  Avoided including ``ndonnx`` when used by the ``scipy`` package.
   (Added in 2.6.3 already.)

-  Avoided including ``setuptools`` for the ``jaxlib`` package.

   Also prevented attempts to query the version from ``jaxlib`` source
   code using git. (Added in 2.6.3 already.)

-  Avoided including ``yaml`` when used by the ``scipy`` package. (Added
   in 2.6.4 already.)

-  Avoided including ``charset_normalizer`` for the ``numpy`` package.
   (Added in 2.6.5 already.)

-  Avoided including ``lxml`` for the ``pandas`` package. (Added in
   2.6.5 already.)

-  Avoided including ``PIL`` (Pillow) for the ``sklearn`` package.
   (Added in 2.6.5 already.)

-  Avoided including ``numba`` when used by the ``smt`` package. (Added
   in 2.6.7 already.)

-  Avoided including more optional ``pygame`` dependencies. (Added in
   2.6.8 already.)

-  Avoided including ``setuptools``, ``tomli``, and ``tomllib`` for the
   ``incremental`` package.

-  Avoided including ``IPython`` when used by the ``rich`` package
   vendored within ``pip``.

-  For reporting purposes, treated usage of ``ipywidgets`` as equivalent
   to using ``IPython``.

-  Added support for ``assert_raises`` within Nuitka's ``numpy.testing``
   stub.

Organizational
==============

-  **UI:** Improved the output format for used command line options.

   Filenames provided as positional arguments now use the report path
   format. Info traces now support an optional leader for intended value
   output, enhancing readability.

-  **Reports:** Saved and restored timing information for cached
   modules.

   This eliminates timing differences based on whether a module was
   loaded from cache, reducing noise in **Nuitka-Watch** comparisons
   where cached module timings previously changed with every new
   compilation.

-  **Actions:** Added compilation report artifacts to all CI runs
   involving empty module compilations.

-  **Debugging:** Enabled the ``--edit`` option to find modules within
   ``.app`` bundles created on macOS. (Added in 2.6.1 already.)

-  **User Manual:** Updated the Nuitka-Action example; linking directly
   to its documentation might be preferable. (Changed in 2.6.1 already.)

-  **Quality:** Enforced ASCII encoding for all Nuitka C files to
   prevent accidental inclusion of non-ASCII characters.

-  **Quality:** Added syntax validation for ``global_replacements``
   result values, similar to existing checks for ``replacements``.

   Also added validation to ensure ``global_replacements_re`` and
   ``replacements_re`` result values are valid regular expressions.

-  **Plugins:** Ensured error messages for illegal module names in
   implicit imports correctly report the originating plugin name.

-  **Quality:** Enabled use of ``clang-format-21`` if available and
   applied formatting changes specific to this newer version.

-  **Quality:** Suppressed ``pylint`` warnings related to ``setuptools``
   usage when running with Python 3.12+.

-  **UI:** Disallowed mixed usage of Anaconda and Poetry *without* an
   active Poetry virtual environment.

   This avoids issues caused by a Poetry bug where it incorrectly sets
   the ``INSTALLER`` metadata for Conda packages in this scenario,
   making reliable detection of Conda packages impossible.

-  **macOS:** Deprecated ``--macos-target-arch`` in favor of the
   standard ``--target-arch`` option, with plans for eventual removal.

-  **Release:** Ensured usage of a compatible ``setuptools`` version
   during ``osc`` uploads.

-  **UI:** Improved the error message for invalid custom anti-bloat
   modes by listing the allowed values.

-  **Release:** Removed CPython test git submodules from the repository.

   These submodules caused issues, such as being cloned during ``pip
   install`` and sometimes failing, potentially breaking Nuitka
   installation.

Tests
=====

-  Enabled passing extra options via the ``NUITKA_EXTRA_OPTIONS``
   environment variable for ``distutils`` test cases involving
   ``pyproject.toml``.

-  Removed the standalone test for the ``gi`` package, as it's better
   covered by Nuitka-Watch and prone to failures in CI due to lack of an
   X11 display.

-  Ensured tests correctly ignore the current directory when necessary
   by using the new ``--python-flag=safe_path``.

   This forces the use of the original source code as intended, rather
   than potentially finding modules in the current directory.

-  Corrected the implementation of the ``retry`` mechanism for
   ``pipenv`` installation within the ``nuitka-watch`` tool.

-  Added support for passing extra options via environment variables to
   the ``nuitka-watch`` tool.

Cleanups
========

-  **Distutils:** Standardized usage to ``--module=package`` where
   appropriate, instead of manually adding package contents, resulting
   in more conventional Nuitka command lines.

-  Refactored ``.pyi`` file creation into a dedicated function,
   simplifying the post-processing code.

Summary
=======

This release was supposed to focus on scalability, but that didn't
happen due to a variety of important issues coming up as well as
unplanned private difficulties.

The added DLL mode will be very interesting to many users, but needs
more polish in future releases.

For compatibility, working with the popular (yet - not yes recommended
**UV-Python**), **Windows** UI fixes for temporary onefile and **macOS**
improvements, as well as improved **Android** support are excellent.

The next release of Nuitka however will have to focus on scalability and
maintenance only. But as usual, not sure if it can happen.

********************
 Nuitka Release 2.6
********************

This release has all-around improvements, with a lot effort spent on bug
fixes in the memory leak domain, and preparatory actions for scalability
improvements.

Bug Fixes
=========

-  **MSYS2:** Path normalization to native Windows format was required
   in more places for the ``MinGW`` variant of **MSYS2**.

   The ``os.path.normpath`` function doesn't normalize to native Win32
   paths with MSYS2, instead using forward slashes. This required manual
   normalization in additional areas. (Fixed in 2.5.1)

-  **UI:** Fix, give a proper error when extension modules asked to
   include failed to be located. instead of a proper error message.
   (Fixed in 2.5.1)

-  Fix, files with illegal module names (containing ``.``) in their
   basename were incorrectly considered as potential sub-modules for
   ``--include-package``. These are now skipped. (Fixed in 2.5.1)

-  **Stubgen:** Improved stability by preventing crashes when stubgen
   encounters code it cannot handle. Exceptions from it are now ignored.
   (Fixed in 2.5.1)

-  **Stubgen:** Addressed a crash that occurred when encountering
   assignments to non-variables. (Fixed in 2.5.1)

-  **Python 3:** Fixed a regression introduced in 2.5 release that could
   lead to segmentation faults in exception handling for generators.
   (Fixed in 2.5.2)

-  **Python 3.11+:** Corrected an issue where dictionary copies of large
   split directories could become corrupted. This primarily affected
   instance dictionaries, which are created as copies until updated,
   potentially causing problems when adding new keys. (Fixed in 2.5.2)

-  **Python 3.11+:** Removed the assumption that module dictionaries
   always contain only strings as keys. Some modules, like
   ``Foundation`` on macOS, use non-string keys. (Fixed in 2.5.2)

-  **Deployment:** Ensured that the ``--deployment`` option correctly
   affects the C compilation process. Previously, only individual
   disables were applied. (Fixed in 2.5.2)

-  **Compatibility:** Fixed a crash that could occur during compilation
   when unary operations were used within binary operations. (Fixed in
   2.5.3)

-  **Onefile:** Corrected the handling of
   ``__compiled__.original_argv0``, which could lead to crashes. (Fixed
   in 2.5.4)

-  **Compatibility:** Resolved a segmentation fault occurring at runtime
   when calling ``tensorflow.function`` with only keyword arguments.
   (Fixed in 2.5.5)

-  **macOS:** Harmless warnings generated for x64 DLLs on arm64 with
   newer macOS versions are now ignored. (Fixed in 2.5.5)

-  **Python 3.13:** Addressed a crash in Nuitka's dictionary code that
   occurred when copying dictionaries due to internal changes in Python
   3.13. (Fixed in 2.5.6)

-  **macOS:** Improved onefile mode signing by applying
   ``--macos-signed-app-name`` to the signature of binaries, not just
   app bundles. (Fixed in 2.5.6)

-  **Standalone:** Corrected an issue where too many paths were added as
   extra directories from the Nuitka package configuration. This
   primarily affected the ``win32com`` package, which currently relies
   on the ``package-dirs`` import hack. (Fixed in 2.5.6)

-  **Python 2:** Prevented crashes on macOS when creating onefile
   bundles with Python 2 by handling negative CRC32 values. This issue
   may have affected other versions as well. (Fixed in 2.5.6)

-  **Plugins:** Restored the functionality of code provided in
   ``pre-import-code``, which was no longer being applied due to a
   regression. (Fixed in 2.5.6)

-  **macOS:** Suppressed the app bundle mode recommendation when it is
   already in use. (Fixed in 2.5.6)

-  **macOS:** Corrected path normalization when the output directory
   argument includes "~".

-  **macOS:** GitHub Actions Python is now correctly identified as a
   Homebrew Python to ensure proper DLL resolution. (Fixed in 2.5.7)

-  **Compatibility:** Fixed a reference leak that could occur with
   values sent to generator objects. Asyncgen and coroutines were not
   affected. (Fixed in 2.5.7)

-  **Standalone:** The ``--include-package`` scan now correctly handles
   cases where both a package init file and competing Python files
   exist, preventing compile-time conflicts. (Fixed in 2.5.7)

-  **Modules:** Resolved an issue where handling string constants in
   modules created for Python 3.12 could trigger assertions, and modules
   created with 3.12.7 or newer failed to load on older Python 3.12
   versions when compiled with Nuitka 2.5.5-2.5.6. (Fixed in 2.5.7)

-  **Python 3.10+:** Corrected the tuple code used when calling certain
   method descriptors. This issue primarily affected a Python 2
   assertion, which was not impacted in practice. (Fixed in 2.5.7)

-  **Python 3.13:** Updated resource readers to accept multiple
   arguments for ``importlib.resources.read_text``, and correctly handle
   ``encoding`` and ``errors`` as keyword-only arguments.

-  **Scons:** The platform encoding is no longer used to decode
   ``ccache`` logs. Instead, ``latin1`` is used, as it is sufficient for
   matching filenames across log lines and avoids potential encoding
   errors. (Fixed in 2.5.7)

-  **Python 3.12+:** Requests to statically link libraries for ``hacl``
   are now ignored, as these libraries do not exist. (Fixed in 2.5.7)

-  **Compatibility:** Fixed a memory leak affecting the results of
   functions called via specs. This primarily impacted overloaded hard
   import operations. (Fixed in 2.5.7)

-  **Standalone:** When multiple distributions for a package are found,
   the one with the most accurate file matching is now selected. This
   improves handling of cases where an older version of a package (e.g.,
   ``python-opencv``) is overwritten with a different variant (e.g.,
   ``python-opencv-headless``), ensuring the correct version is used for
   Nuitka package configuration and reporting. (Fixed in 2.5.8)

-  **Python 2:** Prevented a potential crash during onefile
   initialization on Python 2 by passing the directory name directly
   from the onefile bootstrap, avoiding the use of ``os.dirname`` which
   may not be fully loaded at that point. (Fixed in 2.5.8)

-  **Anaconda:** Preserved necessary ``PATH`` environment variables on
   Windows for packages that require loading DLLs from those locations.
   Only ``PATH`` entries not pointing inside the installation prefix are
   removed. (Fixed in 2.5.8)

-  **Anaconda:** Corrected the ``is_conda_package`` check to function
   properly when distribution names and package names differ. (Fixed in
   2.5.8)

-  **Anaconda:** Improved package name resolution for Anaconda
   distributions by checking conda metadata when file metadata is
   unavailable through the usual methods. (Fixed in 2.5.8)

-  **MSYS2:** Normalized the downloaded gcc path to use native Windows
   slashes, preventing potential compilation failures. (Fixed in 2.5.9)

-  **Python 3.13:** Restored static libpython functionality on Linux by
   adapting to a signature change in an unexposed API. (Fixed in 2.5.9)

-  **Python 3.6+:** Prevented ``asyncgen`` from being resurrected when a
   finalizer is attached, resolving memory leaks that could occur with
   ``asyncio`` in the presence of exceptions. (Fixed in 2.5.10)

-  **UI:** Suppressed the gcc download prompt that could appear during
   ``--version`` output on Windows systems without MSVC or with an
   improperly installed gcc.

-  Ensured compatibility with monkey patched ``os.lstat`` or ``os.stat``
   functions, which are used in some testing scenarios.

-  **Data Composer:** Improved the determinism of the JSON statistics
   output by sorting keys, enabling reliable build comparisons.

-  **Python 3.6+:** Fixed a memory leak in ``asyncgen`` with finalizers,
   which could lead to significant memory consumption when using
   ``asyncio`` and encountering exceptions.

-  **Scons:** Optimized empty generators (an optimization result) to
   avoid generating unused context code, eliminating C compilation
   warnings.

-  **Python 3.6+:** Fixed a reference leak affecting the ``asend`` value
   in ``asyncgen``. While typically ``None``, this could lead to
   observable reference leaks in certain cases.

-  **Python 3.5+:** Improved handling of ``coroutine`` and ``asyncgen``
   resurrection, preventing memory leaks with ``asyncio`` and
   ``asyncgen``, and ensuring correct execution of ``finally`` code in
   coroutines.

-  **Python 3:** Corrected the handling of ``generator`` objects
   resurrecting during deallocation. While not explicitly demonstrated,
   this addresses potential issues similar to those encountered with
   coroutines, particularly for old-style coroutines created with the
   ``types.coroutine`` decorator.

-  **PGO:** Fixed a potential crash during runtime trace collection by
   ensuring timely initialization of the output mechanism.

Package Support
===============

-  **Standalone:** Added inclusion of metadata for ``jupyter_client`` to
   support its own usage of metadata. (Added in 2.5.1)

-  **Standalone:** Added support for the ``llama_cpp`` package. (Added
   in 2.5.1)

-  **Standalone:** Added support for the ``litellm`` package. (Added in
   2.5.2)

-  **Standalone:** Added support for the ``lab_lamma`` package. (Added
   in 2.5.2)

-  **Standalone:** Added support for ``docling`` metadata. (Added in
   2.5.5)

-  **Standalone:** Added support for ``pypdfium`` on Linux. (Added in
   2.5.5)

-  **Standalone:** Added support for using the ``debian`` package.
   (Added in 2.5.5)

-  **Standalone:** Added support for the ``pdfminer`` package. (Added in
   2.5.5)

-  **Standalone:** Included missing dependencies for the
   ``torch._dynamo.polyfills`` package. (Added in 2.5.6)

-  **Standalone:** Added support for ``rtree`` on Linux. The previous
   static configuration only worked on Windows and macOS; this update
   detects it from the module code. (Added in 2.5.6)

-  **Standalone:** Added missing ``pywebview`` JavaScript data files.
   (Added in 2.5.7)

-  **Standalone:** Added support for newer versions of the ``sklearn``
   package. (Added in 2.5.7)

-  **Standalone:** Added support for newer versions of the ``dask``
   package. (Added in 2.5.7)

-  **Standalone:** Added support for newer versions of the
   ``transformers`` package. (Added in 2.5.7)

-  **Windows:** Placed ``numpy`` DLLs at the top level for improved
   support in the Nuitka VM. (Added in 2.5.7)

-  **Standalone:** Allowed excluding browsers when including
   ``playwright``. (Added in 2.5.7)

-  **Standalone:** Added support for newer versions of the ``sqlfluff``
   package. (Added in 2.5.8)

-  **Standalone:** Added support for the ``opencv`` conda package,
   disabling unnecessary workarounds for its dependencies. (Added in
   2.5.8)

-  **Standalone:** Added support for newer versions of the ``soundfile``
   package.

-  **Standalone:** Added support for newer versions of the ``coincurve``
   package.

-  **Standalone:** Added support for newer versions of the
   ``apscheduler`` package.

-  **macOS:** Removed the error and workaround forcing that required
   bundle mode for PyQt5 on macOS, as standalone mode now appears to
   function correctly.

-  **Standalone:** Added support for ``seleniumbase`` package downloads.

New Features
============

-  **Module:** Implemented 2-phase loading for all modules in Python 3.5
   and higher. This improves loading modules as sub-packages in Python
   3.12+, where the loading context is no longer accessible.

-  **UI:** Introduced the ``app`` value for the ``--mode`` parameter.
   This creates an app bundle on macOS and a onefile binary on other
   platforms, replacing the ``--macos-create-app-bundle`` option. (Added
   in 2.5.5)

-  **UI:** Added a ``package`` mode, similar to ``module``, which
   automatically includes all sub-modules of a package without requiring
   manual specification with ``--include-package``.

-  **Module:** Added an option to completely disable the use of
   ``stubgen``. (Added in 2.5.1)

-  **Homebrew:** Added support for ``tcl9`` with the ``tk-inter``
   plugin.

-  **Package Resolution:** Improved handling of multiple distributions
   installed for the same package name. Nuitka now attempts to identify
   the most recently installed distribution, enabling proper recognition
   of different versions in scenarios like ``python-opencv`` and
   ``python-opencv-headless``.

-  **Python 3.13.1 Compatibility:** Addressed an issue where a
   workaround introduced for Python 3.10.0 broke standalone mode in
   Python 3.13.1. (Added in 2.5.6)

-  **Plugins:** Introduced a new feature for absolute source paths
   (typically derived from variables or relative to constants). This
   offers greater flexibility compared to the ``by_code`` DLL feature,
   which may be removed in the future. (Added in 2.5.6)

-  **Plugins:** Added support for ``when`` conditions in ``variable``
   sections within Nuitka Package configuration.

-  **macOS:** App bundles now automatically switch to the containing
   directory when not launched from the command line. This prevents the
   current directory from defaulting to ``/``, which is rarely correct
   and can be unexpected for users. (Added in 2.5.6)

-  **Compatibility:** Relaxed the restriction on setting the compiled
   frame ``f_trace``. Instead of outright rejection, the deployment flag
   ``--no-deployment-flag=frame-useless-set-trace`` can be used to allow
   it, although it will be ignored.

-  **Windows:** Added the ability to detect extension module entry
   points using an inline copy of ``pefile``. This enables
   ``--list-package-dlls`` to verify extension module validity on the
   platform. It also opens possibilities for automatic extension module
   detection on major operating systems.

-  **Watch:** Added support for using ``conda`` packages instead of PyPI
   packages.

-  **UI:** Introduced ``--list-package-exe`` to complement
   ``--list-package-dlls`` for package analysis when creating Nuitka
   Package Configuration.

-  **Windows ARM:** Removed workarounds that are no longer necessary for
   compilation. While the lack of dependency analysis might require
   correction in a hotfix, this configuration should now be supported.

Optimization
============

-  **Scalability:** Implemented experimental code for more compact code
   object usage, leading to more scalable C code and constants usage.
   This is expected to speed up C compilation and code generation in the
   future once fully validated.

-  **Scons:** Added support for C23 embedding of the constants blob.
   This will be utilized with Clang 19+ and GCC 15+, except on Windows
   and macOS where other methods are currently employed.

-  **Compilation:** Improved performance by avoiding redundant path
   checks in cases of duplicated package directories. This significantly
   speeds up certain scenarios where file system access is slow.

-  **Scons:** Enhanced detection of static libpython, including for
   self-compiled, uninstalled Python installations.

Anti-Bloat
==========

-  Improved ``no_docstrings`` support for the ``xgboost`` package.
   (Added in 2.5.7)

-  Avoided unnecessary usage of ``numpy`` for the ``PIL`` package.

-  Avoided unnecessary usage of ``yaml`` for the ``numpy`` package.

-  Excluded ``tcltest`` TCL code when using ``tk-inter``, as these TCL
   files are unused.

-  Avoided using ``IPython`` from the ``comm`` package.

-  Avoided using ``pytest`` from the ``pdbp`` package.

Organizational
==============

-  **UI:** Added categories for plugins in the ``--help`` output.
   Non-package support plugin options are now shown by default.
   Introduced a dedicated ``--help-plugins`` option and highlighted it
   in the general ``--help`` output. This allows viewing all plugin
   options without needing to enable a specific plugin.

-  **UI:** Improved warnings for onefile and OS-specific options. These
   warnings are now displayed unless the command originates from a
   Nuitka-Action context, where users typically build for different
   modes with a single configuration set.

-  **Nuitka-Action:** The default ``mode`` is now ``app``, building an
   application bundle on macOS and a onefile binary on other platforms.

-  **UI:** The executable path in ``--version`` output now uses the
   report path. This avoids exposing the user's home directory,
   encouraging more complete output sharing.

-  **UI:** The Python flavor name is now included in the startup
   compilation message.

-  **UI:** Improved handling of missing Windows version information. If
   only partial version information (e.g., product or file version) is
   provided, an explicit error is given instead of an assertion error
   during post-processing.

-  **UI:** Corrected an issue where the container argument for
   ``run-inside-nuitka-container`` could not be a non-template file.
   (Fixed in 2.5.2)

-  **Release:** The PyPI upload ``sdist`` creation now uses a virtual
   environment. This ensures consistent project name casing, as it is
   determined by the setuptools version. While currently using the
   deprecated filename format, this change prepares for the new format.

-  **Release:** The ``osc`` binary is now used from the virtual
   environment to avoid potential issues with a broken system
   installation, as currently observed on Ubuntu.

-  **Debugging:** Added an experimental option to disable the automatic
   conversion to short paths on Windows.

-  **UI:** Improved handling of external data files that overwrite the
   original file. Nuitka now prompts the user to provide an output
   directory to prevent unintended overwrites. (Added in 2.5.6)

-  **UI:** Introduced the alias ``--include-data-files-external`` for
   the external data files option. This clarifies that the feature is
   not specific to onefile mode and encourages its wider use.

-  **UI:** Allowed ``none`` as a valid value for the macOS icon option.
   This disables the warning about a missing icon when intentionally not
   providing one.

-  **UI:** Added an error check for icon filenames without suffixes,
   preventing cases where the file type cannot be inferred.

-  **UI:** Corrected the examples for ``--include-package-data`` with
   file patterns, which used incorrect delimiters.

-  **Scons:** Added a warning about using gcc with LTO when ``make`` is
   unavailable, as this combination will not work. This provides a
   clearer message than the standard gcc warnings, which can be
   difficult for Python users to interpret.

-  **Debugging:** Added an option to preserve printing during reference
   count tests. This can be helpful for debugging by providing
   additional trace information.

-  **Debugging:** Added a small code snippet for module reference leak
   testing to the Developer Manual.

Tests
=====

-  Temporarily disabled tests that expose regressions in Python 3.13.1
   that mean not to follow.

-  Improved test organization by using more common code for package
   tests. The scanning for test cases and main files now utilizes shared
   code.

-  Added support for testing variations of a test with different extra
   flags. This is achieved by exposing a ``NUITKA_TEST_VARIANT``
   environment variable.

-  Improved detection of commercial-only test cases by identifying them
   through their names rather than hardcoding them in the runner. These
   tests are now removed from the standard distribution to reduce
   clutter.

-  Utilized ``--mode`` options in tests for better control and clarity.
   Standalone mode tests now explicitly check for the application of the
   mode and error out if it's missing. Mode options are added to the
   project options of each test case instead of requiring global
   configuration.

-  Added a test case to ensure comprehensive coverage of external data
   file usage in onefile mode. This helps detect regressions that may
   have gone unnoticed previously.

-  Increased test coverage for coroutines and async generators,
   including checks for ``inspect.isawaitable`` and testing both
   function and context objects.

Cleanups
========

-  Unified the code used for generating source archives for PyPI
   uploads, ensuring consistency between production and standard
   archives.

-  Harmonized the usage of ``include <...>`` vs ``include "..."`` based
   on the origin of the included files, improving code style
   consistency.

-  Removed code duplication in the exception handler generator code by
   utilizing the ``DROP_GENERATOR_EXCEPTION`` functions.

-  Updated Python version checks to reflect current compatibility.
   Checks for ``>=3.4`` were changed to ``>=3``, and outdated references
   to Python 3.3 in comments were updated to simply "Python 3".

-  **Scons:** Simplified and streamlined the code for the command
   options. An ``OrderedDict`` is now used to ensure more stable build
   outputs and prevent unnecessary differences in recorded output.

-  Improved the ``executeToolChecked`` function by adding an argument to
   indicate whether decoding of returned ``bytes`` output to ``unicode``
   is desired. This eliminates redundant decoding in many places.

Summary
=======

This a major release that it consolidates Nuitka big time.

The scalability work has progressed, even if no immediately visible
effects are there yet, the next releases will have them, as this is the
main area of improvement these days.

The memory leaks found are very important and very old, this is the
first time that ``asyncio`` should be working perfect with Nuitka, it
was usable before, but compatibility is now much higher.

Also, this release puts out a much nicer help output and handling of
plugins help, which no longer needs tricks to see a plugin option that
is not enabled (yet), during ``--help``. The user interface is hopefully
more clean due to it.

********************
 Nuitka Release 2.5
********************

This release focused on Python 3.13 support, but also on improved
compatibility, made many performance optimizations, enhanced error
reporting, and better debugging support.

Bug Fixes
=========

-  **Windows:** Fixed a regression in onefile mode that incorrectly
   handled program and command line paths containing spaces. Fixed in
   2.4.4 already.

-  **Windows:** Corrected an issue where console output handles were
   being opened with closed file handles. Fixed in 2.4.2 already.

-  **Standalone:** Restored the ability to use trailing slashes on the
   command line to specify the target directory for data files on
   Windows. Fixed in 2.4.2 already.

-  **Compatibility:** Fixed a parsing error that occurred with relative
   imports in ``.pyi`` files, which could affect some extension modules
   with available source code. Fixed in 2.4.3 already.

-  **Modules:** Ensured that extension modules load correctly into
   packages when using Python 3.12. Fixed in 2.4.4 already.

-  **Windows:** Improved command line handling for onefile mode to
   ensure full compatibility with quoting. Fixed in 2.4.4 already.

-  **Data Directories:** Allowed the use of non-normalized paths on the
   command line when specifying data directories. Fixed in 2.4.5
   already.

-  **Python 3.11+:** Fixed an issue where ``inspect`` module functions
   could raise ``StopIteration`` when examining compiled functions on
   the stack. Fixed in 2.4.5 already.

-  **importlib_metadata:** Improved compatibility with
   ``importlib_metadata`` by handling cases where it might be broken,
   preventing potential compilation crashes. Fixed in 2.4.5 already.

-  **Plugins:** Fixed a crash that occurred when using the
   ``no_asserts`` YAML configuration option. Fixed in 2.4.6 already.

-  **Scons:** Improved error tolerance when reading ``ccache`` log files
   to prevent crashes on Windows caused by non-ASCII module names or
   paths. Fixed in 2.4.11 already.

-  **Scons:** Prevented the C standard option from being applied to C++
   compilers, resolving an issue with the splash screen on Windows when
   using Clang. Fixed in 2.4.8 already.

-  **macOS:** Enhanced handling of DLL self-dependencies to accommodate
   cases where DLLs use both ``.so`` and ``.dylib`` extensions for
   self-references. Fixed in 2.4.8 already.

-  **Compatibility:** Fixed a memory leak that occurred when using
   ``deepcopy`` on compiled methods. Fixed in 2.4.9 already.

-  **MSYS2:** Excluded the ``bin`` directory from being considered a
   system DLL folder when determining DLL inclusion. Fixed in 2.4.9
   already.

-  **Python 3.10+:** Fixed a crash that could occur when a ``match``
   statement failed to match a class with arguments. Fixed in 2.4.9
   already.

-  **MSYS2:** Implemented a workaround for non-normalized paths returned
   by ``os.path.normpath`` in **MSYS2** Python environments. Fixed in
   2.4.11 already.

-  **Python 3.12:** Resolved an issue where Nuitka's constant code was
   triggering assertions in Python 3.12.7. Fixed in 2.4.10 already.

-  **UI:** Ensured that the ``--include-package`` option includes both
   Python modules and extension modules that are sub-modules of the
   specified package. Fixed in 2.4.11 already.

-  **Windows:** Prevented encoding issues with CMD files used for
   accelerated mode on Windows.

-  **Standalone:** Improved the standard library scan to avoid assuming
   the presence of specific files, which might have been deleted by the
   user or a Python distribution.

-  **Compatibility:** Added ``suffix``, ``suffixes``, and ``stem``
   attributes to Nuitka resource readers to improve compatibility with
   file objects.

-  **Compatibility:** Backported the error message change for ``yield
   from`` used at the module level, using dynamic detection instead of
   hardcoded text per version.

-  **Compatibility:** Fixed an issue where calling built-in functions
   with keyword-only arguments could result in errors due to incorrect
   argument passing.

-  **Compatibility:** Fixed reference leaks that occurred when using
   ``list.insert`` and ``list.index`` with 2 or 3 arguments.

-  **Windows:** Prioritized relative paths over absolute paths for the
   result executable when absolute paths are not file system encodable.
   This helps address issues related to non-ASCII short paths on some
   Chinese systems.

-  **Compatibility:** Improved compatibility with C extensions by
   handling cases where the attribute slot is not properly implemented,
   preventing potential segfaults.

-  **Compatibility:** Prevent the leakage of ``sys.frozen`` when using
   the ``multiprocessing`` module and its plugin, resolving a
   long-standing TODO and potentially breaking compatibility with
   packages that relied on this behavior.

-  **Compatibility:** Fixed an issue where matching calls with
   keyword-only arguments could lead to incorrect optimization and
   argument passing errors.

-  **Compatibility:** Corrected the handling of iterators in for loops
   to avoid assuming the presence of slots, preventing potential issues.

-  **macOS:** Added support for cyclic DLL dependencies, where DLLs have
   circular references.

-  **Compatibility:** Ensured the use of updated expressions during
   optimization phase for side effects to prevent crashes caused by
   referencing obsolete information.

-  **Python 3.10+:** Fixed a crash that could occur in complex cases
   when re-formulating ``match`` statements.

-  **Python 3.4-3.5:** Corrected an issue in Nuitka's custom
   ``PyDict_Next`` implementation that could lead to incorrect results
   in older Python 3 versions.

-  **Python 3.10+:** Ensured that ``AttributeError`` is raised with the
   correct keyword arguments, avoiding a ``TypeError`` that occurred
   previously.

-  **Plugins:** Added a data file function that avoids loading packages,
   preventing potential crashes caused by incompatible dependencies
   (e.g., ``numpy`` versions).

-  **Compatibility:** Ensured that Nuitka's package reader closes data
   files after reading them to prevent resource warnings in certain
   Python configurations.

-  **Standalone:** Exposed ``setuptools`` contained vendor packages in
   standalone distributions to match the behavior of the ``setuptools``
   package.

-  **Accelerated Mode:** Enabled the ``django`` module parameter in
   accelerated mode to correctly detect used extensions.

-  **Compatibility:** Prevented resource warnings for unclosed files
   when trace outputs are sent to files via command line options.

-  **Compatibility:** Enabled the use of ``xmlrpc.server`` without
   requiring the ``pydoc`` module.

-  **Plugins:** Fixed an issue in the ``anti-bloat`` configuration where
   ``change_function`` and ``change_classes`` ignored "when" clauses,
   leading to unintended changes.

-  **Python 3.12 (Linux):** Enhanced static ``libpython`` handling for
   Linux. Static ``libpython`` is now used only when the inline copy is
   available (not in official Debian packages). The inline copy of
   ``hacl`` is used for all Linux static ``libpython`` uses with Python
   3.12 or higher.

-  **Standalone:** Further improved the standard library scan to avoid
   assuming the presence of files that might have been manually deleted.

-  **UI:** Fixed the ``--include-raw-dir`` option, which was not
   functioning correctly. Only the Nuitka Package configuration was
   being used previously.

Package Support
===============

-  **arcade:** Improved standalone configuration for the ``arcade``
   package. Added in 2.4.3 already.

-  **license-expression:** Added a missing data file for the
   ``license-expression`` package in standalone distributions. Added in
   2.4.6 already.

-  **pydantic:** Included a missing implicit dependency required for
   deprecated decorators in the ``pydantic`` package to function
   correctly in standalone mode. Fixed in 2.4.5 already.

-  **spacy:** Added a missing implicit dependency for the ``spacy``
   package in standalone distributions. Added in 2.4.7 already.

-  **trio:** Updated standalone support for newer versions of the
   ``trio`` package. Added in 2.4.8 already.

-  **tensorflow:** Updated standalone support for newer versions of the
   ``tensorflow`` package. Added in 2.4.8 already.

-  **pygame-ce:** Added standalone support for the ``pygame-ce``
   package. Added in 2.4.8 already.

-  **toga:** Added standalone support for newer versions of the ``toga``
   package on Windows. Added in 2.4.9 already.

-  **django:** Implemented a workaround for a ``django`` debug feature
   that attempted to extract column numbers from compiled frames. Added
   in 2.4.9 already.

-  **PySide6:** Improved standalone support for ``PySide6`` on macOS by
   allowing the recognition of potentially unusable plugins. Added in
   2.4.9 already.

-  **polars:** Added a missing dependency for the ``polars`` package in
   standalone distributions. Added in 2.4.9 already.

-  **django:** Enhanced handling of cases where the ``django`` settings
   module parameter is absent in standalone distributions. Added in
   2.4.9 already.

-  **win32ctypes:** Included missing implicit dependencies for
   ``win32ctypes`` modules on Windows in standalone distributions. Added
   in 2.4.9 already.

-  **arcade:** Added a missing data file for the ``arcade`` package in
   standalone distributions. Added in 2.4.9 already.

-  **PySide6:** Allowed ``PySide6`` extras to be optional on macOS in
   standalone distributions, preventing complaints about missing DLLs
   when they are not installed. Added in 2.4.11 already.

-  **driverless-selenium:** Added standalone support for the
   ``driverless-selenium`` package. Added in 2.4.11 already.

-  **tkinterdnd2:** Updated standalone support for newer versions of the
   ``tkinterdnd2`` package. Added in 2.4.11 already.

-  **kivymd:** Updated standalone support for newer versions of the
   ``kivymd`` package. Added in 2.4.11 already.

-  **gssapi:** Added standalone support for the ``gssapi`` package.
   Added in 2.4.11 already.

-  **azure.cognitiveservices.speech:** Added standalone support for the
   ``azure.cognitiveservices.speech`` package on macOS.

-  **mne:** Added standalone support for the ``mne`` package.

-  **fastapi:** Added a missing dependency for the ``fastapi`` package
   in standalone distributions.

-  **pyav:** Updated standalone support for newer versions of the
   ``pyav`` package.

-  **py_mini_racer:** Added standalone support for the ``py_mini_racer``
   package.

-  **keras:** Improved standalone support for ``keras`` by extending its
   sub-modules path to include the ``keras.api`` sub-package.

-  **transformers:** Updated standalone support for newer versions of
   the ``transformers`` package.

-  **win32com.server.register:** Updated standalone support for newer
   versions of the ``win32com.server.register`` package.

-  **Python 3.12+:** Added support for ``distutils`` in ``setuptools``
   for Python 3.12 and later.

-  **cv2:** Enabled automatic scanning of missing implicit imports for
   the ``cv2`` package in standalone distributions.

-  **lttbc:** Added standalone support for the ``lttbc`` package.

-  **win32file:** Added a missing dependency for the ``win32file``
   package in standalone distributions.

-  **kivy:** Fixed an issue where the ``kivy`` clipboard was not working
   on Linux due to missing dependencies in standalone distributions.

-  **paddleocr:** Added missing data files for the ``paddleocr`` package
   in standalone distributions.

-  **playwright:** Added standalone support for the ``playwright``
   package with a new plugin.

-  **PySide6:** Allowed ``PySide6`` extras to be optional on macOS in
   standalone distributions, preventing complaints about missing DLLs
   when they are not installed.

New Features
============

-  **Python 3.13:** Added experimental support for Python 3.13.

   .. warning::

      Python 3.13 support is not yet recommended for production use due
      to limited testing. On Windows, only MSVC and ClangCL are
      currently supported due to workarounds needed for incompatible
      structure layouts.

-  **UI:** Introduced a new ``--mode`` selector to replace the options
   ``--standalone``, ``--onefile``, ``--module``, and
   ``--macos-create-app-bundle``.

   .. note::

      The ``app`` mode creates an app bundle on macOS and a onefile
      binary on other operating systems to provide the best deployment
      option for each platform.

-  **Windows:** Added a new ``hide`` choice for the
   ``--windows-console-mode`` option. This generates a console program
   that hides the console window as soon as possible, although it may
   still briefly flash.

-  **UI:** Added the ``--python-flag=-B`` option to disable the use of
   bytecode cache (``.pyc``) files during imports. This is mainly
   relevant for accelerated mode and dynamic imports in non-isolated
   standalone mode.

-  **Modules:** Enabled the generation of type stubs (``.pyi`` files)
   for compiled modules using an inline copy of ``stubgen``. This
   provides more accurate and informative type hints for compiled code.

   .. note::

      Nuitka also adds implicit imports to compiled extension modules,
      ensuring that dependencies are not hidden.

-  **Plugins:** Changed the data files configuration to a list of items,
   allowing the use of ``when`` conditions for more flexible control.
   Done in 2.4.6 already.

-  **Onefile:** Removed the MSVC requirement for the splash screen in
   onefile mode. It now works with MinGW64, Clang, and ClangCL. Done for
   2.4.8 already.

-  **Reports:** Added information about the file system encoding used
   during compilation to help debug encoding issues.

-  **Windows:** Improved the ``attach`` mode for
   ``--windows-console-mode`` when forced redirects are used.

-  **Distutils:** Added the ability to disable Nuitka in
   ``pyproject.toml`` builds using the ``build_with_nuitka`` setting.
   This allows falling back to the standard ``build`` backend without
   modifying code or configuration. This setting can also be passed on
   the command line using ``--config-setting``.

-  **Distutils:** Added support for commercial file embedding in
   ``distutils`` packages.

-  **Linux:** Added support for using uninstalled self-compiled Python
   installations on Linux.

-  **Plugins:** Enabled the ``matplotlib`` plugin to react to active Qt
   and ``tkinter`` plugins for backend selection.

-  **Runtime:** Added a new ``original_argv0`` attribute to the
   ``__compiled__`` value to provide access to the original start value
   of ``sys.argv[0]``, which might be needed by applications when Nuitka
   modifies it to an absolute path.

-  **Reports:** Added a list of DLLs that are actively excluded because
   they are located outside of the PyPI package.

-  **Plugins:** Allowed plugins to override the compilation mode for
   standard library modules when necessary.

Optimization
============

-  **Performance:** Implemented experimental support for "dual types",
   which can significantly speed up integer operations in specific cases
   (achieving speedups of 12x or more in some very specific loops). This
   feature is still under development but shows promising potential for
   future performance gains, esp. when combined with future PGO (Profile
   Guided Optimization) work revealing likely runtime types more often
   and more types being covered.

-  **Performance:** Improved the speed of module variable access.

      -  For Python 3.6 to 3.10, this optimization utilizes dictionary
         version tags but may be less effective when module variables
         are frequently written to.

      -  For Python 3.11+, it relies on dictionary key versions, making
         it less susceptible to dictionary changes but potentially
         slightly slower for cache hits compared to Python 3.10.

-  **Performance:** Accelerated string dictionary lookups for Python
   3.11+ by leveraging knowledge about the key and the module
   dictionary's likely structure. This also resolves a previous TODO
   item, where initial 3.11 support was not as fast as our support for
   3.10 was in this domain.

-  **Performance:** Optimized module dictionary updates to occur only
   when values actually change, improving caching efficiency.

-  **Performance:** Enhanced exception handling by removing bloat in the
   abstracted differences between Python 3.12 and earlier versions. This
   simplifies the generated C code, reduces conversions, and improves
   efficiency for all Python versions. This affects both C compile time
   and runtime performance favorably and solves a huge TODO for Python
   3.12 performance.

-  **Performance:** Removed the use of CPython APIs calls for accessing
   exception context and cause values, which can be slow.

-  **Performance:** Utilized Nuitka's own faster methods for creating
   ``int`` and ``long`` values, avoiding slower CPython API calls.

-  **Performance:** Implemented a custom variant of
   ``_PyGen_FetchStopIterationValue`` to avoid CPython API calls in
   generator handling, further improving performance on generators,
   coroutines and asyncgen.

-  **Windows:** Aligned with CPython's change in reference counting
   implementation on Windows for Python 3.12+, which improves
   performance with LTO (Link Time Optimization) enabled.

-  **Optimization:** Expanded static optimization to include unary
   operations, improving the handling of number operations and preparing
   for full support of dual types.

-  **Optimization:** Added static optimization for ``os.stat`` and
   ``os.lstat`` calls.

-  **Performance:** Passed the exception state directly into unpacking
   functions, eliminating redundant exception fetching and improving
   code efficiency.

-  **Performance:** Introduced a dedicated helper for unpacking length
   checks, resulting in faster and more compact code helping scalability
   as well.

-  **Performance:** Generated more efficient code for raising built-in
   exceptions by directly creating them through the base exception's
   ``new`` method instead of calling them as functions. This can speed
   up some things by a lot.

-  **Performance:** Optimized exception creation by avoiding unnecessary
   tuple allocations for empty exceptions. This hack avoids hitting the
   memory allocator as much.

-  **Performance:** Replaced remaining uses of ``PyTuple_Pack`` with
   Nuitka's own helpers to avoid CPython API calls.

-  **Code Generation:** Replaced implicit exception raise nodes with
   direct exception creation nodes for improved C code generation.

-  **Windows:** Aligned with CPython's change in managing object
   reference counters on Windows for Python 3.12+, improving performance
   with LTO enabled.

-  **Performance:** Removed remaining CPython API calls when creating
   ``int`` values in various parts of the code, including specialization
   code, helpers, and constants loading.

-  **Windows:** Avoided scanning for DLLs in the ``PATH`` environment
   variable when they are not intended to be used from the system. This
   prevents potential crashes related to non-encodable DLL paths and
   makes those scans faster too.

-  **Windows:** Updated to a newer MinGW64 version from 13.2 to 14.2 for
   potentially improved binary code generation with that compiler.

-  **Code Size:** Reduced the size of constant blobs by avoiding
   module-level constants for the global values ``-1``, ``0``, and
   ``1``.

-  **Code Generation:** Improved code generation for variables by
   directly placing ``NameError`` exceptions into the thread state when
   raised, making for more compact C code.

-  **Optimization:** Statically optimized the ``sys.ps1`` and
   ``sys.ps2`` values to not exist (unless in module mode), potentially
   enabling more static optimization in packages that detect interactive
   usage checking them.

-  **Performance:** Limited the use of ``tqdm`` locking to no-GIL and
   Scons builds where threading is actively used.

-  **Optimization:** Implemented a faster check for non-frame statement
   sequences by decoupling frames and normal statement sequences and
   using dedicated accessors. This improves performance during the
   optimization phase.

Anti-Bloat
==========

-  Prevented the inclusion of ``importlib_metadata`` for the ``numpy``
   package. Added in 2.4.2 already.

-  Avoided the use of ``dask`` in the ``pandera`` package. Added in
   2.4.5 already.

-  Removed ``numba`` for newer versions of the ``shap`` package. Added
   in 2.4.6 already.

-  Prevented attempts to include both Python 2 and Python 3 code for the
   ``aenum`` package, avoiding ``SyntaxError`` warnings. Added in 2.4.7
   already.

-  Enhanced handling for the ``sympy`` package. Added in 2.4.7 already.

-  Allowed ``pydoc`` for the ``pyqtgraph`` package. Added in 2.4.7
   already.

-  Avoided ``pytest`` in the ``time_machine`` package. Added in 2.4.9
   already.

-  Avoided ``pytest`` in the ``anyio`` package.

-  Avoided ``numba`` in the ``pandas`` package.

-  Updated anti-bloat measures for newer versions of the ``torch``
   package with increased coverage.

-  Avoided ``pygame.tests`` and ``cv2`` for the ``pygame`` package.

-  Allowed ``unittest`` in the ``absl.testing`` package.

-  Allowed ``setuptools`` in the ``tufup`` package.

-  Avoided test modules when using the ``bsdiff4`` package.

-  Treated the use of the ``wheel`` module the same as using the
   ``setuptools`` package.

Organizational
==============

-  **Development Environment:** Added experimental support for a
   devcontainer to the repository, providing an easier way to set up a
   Linux-based development environment. This feature is still under
   development and may require further refinement.

-  **Issue Reporting:** Clarified the issue reporting process on GitHub,
   emphasizing the importance of testing reproducers against Python
   first to ensure the issue is related to Nuitka.

-  **Issue Reporting:** Discouraged the use of ``--deployment`` in issue
   reports, as it hinders the automatic identification of issues, that
   should be the first thing to remove.

-  **UI:** Improved the clarity of help message of the option for
   marking data files as external, emphasizing that files must be
   included before being used.

-  **UI:** Added checks to the Qt plugins to ensure that specified
   plugin families exist, preventing unnoticed errors.

-  **UI:** Implemented heuristic detection of terminal link support,
   paving the way for adding links to options and groups in the command
   line interface.

-  **UI:** Removed obsolete caching-related options from the help
   output, as they have been replaced by more general options.

-  **Plugins:** Improved error messages when retrieving information from
   packages during compilation.

-  **Quality:** Implemented a workaround for an ``isort`` bug that
   prevented it from handling UTF-8 comments.

-  **Quality:** Updated GitHub actions to use ``clang-format-20``.

-  **Quality:** Updated to the latest version of ``black`` for code
   formatting.

-  **Release Process:** Updated the release script tests for Debian and
   PyPI to use the correct runner names. (Changed in 2.4.1 already.

-  **UI:** Disabled progress bar locking, as Nuitka currently doesn't
   utilize threads.

-  **UI:** Added heuristic detection of terminal link support and
   introduced an experimental terminal link as a first step towards a
   more interactive command line interface.

-  **Debugging:** Fixed a crash in the "explain reference counts"
   feature that could occur with unusual ``dict`` values mistaken for
   modules.

-  **Debugging:** Included reference counts of tracebacks when dumping
   reference counts at program end.

-  **Debugging:** Added assertions and traces to improve debugging of
   input/output handling.

-  **Quality:** Added checks for configuration module names in Nuitka
   package configuration to catch errors caused by using filenames
   instead of module names.

-  **UI:** Removed obsolete options controlling cache behavior,
   directing users to the more general cache options.

-  **Scons:** Ensured that the ``CC`` environment variable is used
   consistently for ``--version`` and onefile bootstrap builds, as well
   as the Python build, preventing inconsistencies in compiler usage and
   outputs.

-  **Distutils:** Added the ``compiled-package-hidden-by-package``
   mnemonic for use in ``distutils`` to handle the expected warning when
   a Python package is replaced with a compiled package and the Python
   code is yet to be deleted.

-  **Dependency Management:** Started experimental support for
   downloading Nuitka dependencies like ``ordered-set``. This feature is
   not yet ready for general use.

Tests
=====

-  Added Python 3.13 to the GitHub Actions test matrix.

-  Significantly enhanced construct-based tests for clearer results. The
   new approach executes code with a boolean flag instead of generating
   different code, potentially leading to the removal of custom
   templating.

-  Removed the ``2to3`` conversion code from the test suite, as it is
   being removed from newer Python versions. Tests are now split with
   version requirements as needed.

-  Fixed an issue where the test runner did not discover and use Python
   3.12+, resulting in insufficient test coverage for those versions on
   GitHub Actions.

-  Ensured that the ``compare_with_cpython`` test function defaults to
   executing the system's Python interpreter instead of relying on the
   ``PYTHON`` environment variable.

-  Set up continuous integration with Azure Pipelines to run Nuitka
   tests against the factory branch on each commit.

-  Enforced the use of static ``libpython`` for construct-based tests to
   eliminate DLL call overhead and provide more accurate performance
   measurements.

-  Improved the robustness of many construct tests, making them less
   sensitive to unrelated optimization changes.

-  Removed a test that was only applicable to Nuitka Commercial, as it
   was not useful to always skip it in the standard version. Commercial
   tests are now also recognized by their names.

-  Added handling for segmentation faults in ``distutils`` test cases,
   providing debug output for easier diagnosis of these failures.

-  Prevented resource warnings for unclosed files in a reflected test.

Cleanups
========

-  **WASI:** Corrected the signatures of C function getters and setters
   for compiled types in ``WASI`` to ensure they match the calling
   conventions. Casts are now performed locally to the compiled types
   instead of in the function signature. Call entries also have the
   correct signature used by Python C code.

-  **WASI:** Improved code cleanliness by adhering to ``PyCFunction``
   signatures in ``WASI``.

-  **Code Generation:** Fixed a regression in code generation that
   caused misaligned indentation in some cases.

-  **Code Formatting:** Changed some code for identical formatting with
   ``clang-format-20`` to eliminate differences between the new and old
   versions.

-  **Caching:** Enforced proper indentation in Nuitka cache files stored
   in JSON format.

-  **Code Cleanliness:** Replaced checks for Python 3.4 or higher with
   checks for Python 3, simplifying the code and reflecting the fact
   that Python 3.3 is no longer supported.

-  **Code Cleanliness:** Removed remaining Python 3.3 specific code from
   frame templates.

-  **Code Cleanliness:** Performed numerous spelling corrections and
   renamed internal helper functions for consistency and clarity.

-  **Plugins:** Renamed the ``get_module_directory`` helper function in
   the Nuitka Package configuration to remove the leading underscore,
   improving readability.

-  **Plugins:** Moved the ``numexpr.cpuinfo`` workaround to the
   appropriate location in the Nuitka Package configuration, resolving
   an old TODO item.

Summary
=======

This a major release that brings support for Python 3.13, relatively
soon after its release.

Our plugin system and Nuitka plugin configuration was used a lot for
support of many more third-party packages, and numerous other
enhancements in the domain of avoiding bloat.

This release focuses on improved compatibility, new break through
performance optimizations, to build on in the future, enhanced error
reporting, and better debugging support.

********************
 Nuitka Release 2.4
********************

This release largely contains bug fixes for the previous changes, but
also finishes full compatibility with the ``match`` statements of 3.10,
something that was long overdue since there were always some
incompatible behaviors there.

In terms of bug fixes, it's also huge. An upgrade is required,
especially for new ``setuptools`` that made compiled programs segfault
at startup.

.. contents:: Table of Contents
   :depth: 1
   :local:
   :class: page-toc

Bug Fixes
=========

-  UI: Fix, we had reversed ``disable`` / ``force`` and wrong option
   name recommendation for ``--windows-console-mode`` when the user used
   old-style options.

-  Python3.10+: Fix, must not check for ``len`` greater or equal of 0 or
   for sequence ``match`` cases. That is unnecessary and incompatible
   and can raise exceptions with custom sequences not implementing
   ``__len__``. Fixed in 2.3.1 already.

-  Python3.10+: Fix, ``match`` sequence with final star arguments failed
   in some cases to capture the rest. The assigned value then was
   empty.when it shouldn't have been. Fixed in 2.3.1 already.

-  Python3.8+: Fix, calls to variable args functions now need to be done
   differently, or else they can crash, as was observed with 3.10 in PGO
   instrumentation, at least. Fixed in 2.3.1 already.

-  PGO: Fix, using ``nuitka-run`` did not execute the program created as
   expected. Fixed in 2.3.1 already.

-  Linux: Support extension modules used as DLLs by other DLLs or
   extension modules. That makes newer ``tensorflow`` and potentially
   more packages work again. Fixed in 2.3.1 already.

-  Python3.10+: Matches classes were not fully compatible.

   We need to check against case-defined class ``__match_args__``, not
   the matched value type ``__match_args`` that is not necessarily the
   same.

   Also, properly annotating the exception exit of subscript matches;
   the subscript value can indeed raise an exception.

   Collect keyword and positional match values in one go and detect
   duplicate attributes used, which we previously did not.

-  Scons: Fix, do not crash when ``clang`` is not reporting its version
   correctly. It happened if **Clang** usage was required with
   ``--clang`` option but not installed. Fixed in 2.3.2 already.

-  Debian: Fix, detecting the **Debian** flavor of Python was not
   working anymore, and as a result, the intended defaults were no
   longer applied by **Nuitka**, leading to incorrect suggestions that
   didn't work. Fixed in 2.3.3 already.

-  Ubuntu: Fix, the static link library for Python 3.12 is not usable
   unless we provide parts of **HACL** for the ``sha2`` module so as not
   to cause link errors. Fixed in 2.3.3 already.

-  Standalone: Fix, importing newer ``pkg_resources`` was crashing.
   Fixed in 2.3.3 already.

-  Python3.11+: Added support for newer Python with ``dill-compat``.
   Fixed in 2.3.4 already.

-  Standalone: Support locating Windows icons for ``pywebview``. Fixed
   in 2.3.4 already.

-  Standalone: Added support for ``spacy`` related packages. Fixed in
   2.3.4 already.

-  Python3.12: Fix, our workaround for ``cv2`` support cannot use the
   ``imp`` module anymore. Fixed in 2.3.4 already.

-  Compatibility: Added support for ``__init__`` files that are
   extension modules. Architecture checks for macOS were false negatives
   for them, and the case insensitive import scan failed to find them on
   Windows. Fixed in 2.3.4 already.

-  Standalone: Added missing dependencies for standard library extension
   modules, mainly exhibited on macOS. Fixed in 2.3.4 already.

-  Windows: Fix build failures on mapped network drives. Fixed in 2.3.4
   already.

-  Python3.12: Fix, need to set frame ``prev_inst`` or else ``f_lasti``
   is random. Some packages; for example PySide6; use this to check what
   bytecode calls them or how they import them and it could crash when
   attempting it. Fixed in 2.3.6 already.

-  Fix, fork bomb in ``cpuinfo`` package no longer happens. Fixed in
   2.3.8 already.

-  Nuitka-Python: Fix, cannot ask for shared library prefixes. Fixed in
   2.3.8 already.

-  Standalone: Make sure ``keras`` package dependency for ``tensorflow``
   is visible. Fixed in 2.3.10 already.

-  Linux: Fix, for static executables we should ignore errors setting a
   DLL load path. Fixed in 2.3.10 already.

-  Compatibility: Fix, nuitka resource readers also need to have
   ``.parent`` attribute. Fixed in 2.3.10 already.

-  Fix, need to force no-locale language outputs for tools outputs on
   non-Windows. Our previous methods were not forcing enough.

   For non-Windows this makes Nuitka work on systems with locales active
   for message outputs only. Fixed in 2.3.10 already.

-  Fix, was not using proper result value for ``SET_ATTRIBUTE`` to check
   success in a few corner cases. Fixed in 2.3.10 already.

-  Windows: Retry deleting dist and build folders, allowing users to
   recognize still running programs and not crashing on Anti-Virus
   software still locking parts of them.

-  Fix, ``dict.fromkeys`` didn't give compatible error messages for no
   args given.

-  Fix, output correct unsupported exception messages for in-place
   operations

   For in-place ``**``, it was also incompatible, since it must not
   mention the ``pow`` function.

-  Fix, included metadata could lead to instable code generation. We
   were using a dictionary for it, but that is not as stable order for
   the C compiler to fully benefit.

-  Fix, including data files for packages that are extension modules was
   not working yet.

-  macOS: Detect the DLL path of ``libpython`` (if used) by looking at
   dependencies of the running Python binary rather than encoding what
   CPython does. Doing that covers other Python flavors as well.

-  Fix, need to prefer extension modules over Python code for packages.

-  Fix, immutable constant values are not to be treated as very trusted.

-  Python3: Fix, the ``__loader__`` attribute of a module should be an
   object and not only the class, otherwise only static methods can
   work.

-  Python3: Added ``.name`` and ``.path`` attributes to Nuitka loader
   objects for enhanced compatibility with code that expects source code
   loaders.

-  Fix, the ``sys.argv[0]`` needs to be absolute for best usability.

   For ``dirname(sys.argv[0])`` to be usable even if the program is
   launched via ``PATH`` environment by a shell, we cannot rely on how
   we are launched since that won't be a good path, unlike with Python
   interpreter, where it always is.

-  Standalone: Fix, adding missing dependencies for some crypto
   packages.

-  Python3.12: Need to write to thread local variable during import.
   This however doesn't work for Windows and non-static libpython
   flavors in general.

-  macOS: Enforce using system ``codesign`` as the Anaconda one is not
   working for us.

-  Fix, we need to read ``.pyi`` files as source code. Otherwise unicode
   characters can cause crashes.

-  Standalone: Fix, some packages query private values for distribution
   objects, so use the same attribute name for the path.

-  Multidist: Make sure to follow the multidist reformulation modules.
   Otherwise in accelerated mode, these could end up not being included.

-  Fix, need to hold a reference of the iterable while converting it to
   ``list``.

-  Plugins: Fix, this wasn't properly ignoring ``None`` values in load
   descriptions as intended.

-  macOS: Need to allow DLLs from all Homebrew paths.

-  Reports: Do not crash during report writing for very early errors.

-  Python3.11+: Fix, need to make sure we have ``split`` as a constant
   value when using exception groups.

-  Debian: More robust against problematic distribution folders with no
   metadata, these apparently can happen with OS upgrades.

-  Fix, was leaking exception in case of ``--python-flag=-m`` mode that
   could cause errors.

-  Compatibility: Close standard file handles on process forks as
   CPython does. This should enhance things for compilations using
   ``attach`` on Windows.

Package Support
===============

-  Standalone: Added data file for older ``bokeh`` version. Fixed in
   2.3.1 already.

-  Standalone: Support older ``pandas`` versions as well.

-  Standalone: Added data files for ``panel`` package.

-  Standalone: Added support for the newer ``kivy`` version and added
   macOS support as well. Fixed in 2.3.4 already.

-  Standalone: Include all ``kivy.uix`` packages with ``kivy``, so their
   typical config driven usage is not too hard.

-  Standalone: Added implicit dependencies of ``lxml.sax`` module. Fixed
   in 2.3.4 already.

-  Standalone: Added implicit dependencies for ``zeroconf`` package.
   Fixed in 2.3.4 already.

-  Standalone: Added support for ``numpy`` version 2. Fixed in 2.3.7
   already.

-  Standalone: More complete support for ``tables`` package. Fixed in
   2.3.8 already.

-  Standalone: Added implicit dependencies for ``scipy.signal`` package.
   Fixed in 2.3.8 already.

-  Standalone: Added support for ``moviepy`` and ``imageio_ffmeg``
   packages. Fixed in 2.3.8 already.

-  Standalone: Added support for newer ``scipy``. Fixed in 2.3.10
   already.

-  Standalone: Added data files for ``bpy`` package. For full support
   more work will be needed.

-  Standalone: Added support for ``nes_py`` and ``gym_tetris`` packages.

-  Standalone: Added support for ``dash`` and ``plotly``.

-  Standalone: Added support for ``usb1`` package.

-  Standalone: Added support for ``azure.cognitiveservices.speech``
   package.

-  Standalone: Added implicit dependencies for ``tinycudann`` package.

-  Standalone: Added support for newer ``win32com.server.register``.

-  Standalone: Added support for ``jaxtyping`` package.

-  Standalone: Added support for ``open3d`` package.

-  Standalone: Added workaround for ``torch`` submodule import function.

-  Standalone: Added support for newer ``paddleocr``.

New Features
============

-  Experimental support for Python 3.13 beta 3. We try to follow its
   release cycle closely and aim to support it at the time of CPython
   release. We also detect no-GIL Python and can make use of it. The GIL
   status is output in the ``--version`` format and the GIL usage is
   available as a new ``{GIL}`` variable for project options.

-  Scons: Added experimental option
   ``--experimental=force-system-scons`` to enforce system Scons to be
   used. That allows for the non-use of inline copy, which can be
   interesting for experiments with newer Scons releases. Added in 2.3.2
   already.

-  Debugging: A new non-deployment handler helps when segmentation
   faults occurred. The crashing program then outputs a message pointing
   to a page with helpful information unless the deployment mode is
   active.

-  Begin merging changes for WASI support. Parts of the C changes were
   merged and for other parts, command line option ``--target=wasi`` was
   added, and we are starting to address cross platform compilation for
   it. More work will be necessary to fully merge it, right not it
   doesn't work at all yet.

-  PGO: Added support for using it in standalone mode as well, so once
   we use it more, it will immediately be practical.

-  Make the ``--list-package-dlls`` use plugins as well, and make
   ``delvewheel`` and announce its DLL path internally, too. Listing
   DLLs for packages using plugins can use these paths for more complete
   outputs.

-  Plugins: The ``no-qt`` plugin was usable in accelerated mode.

-  Reports: Added included metadata and reasons for it.

-  Standalone: Added support for ``spacy`` with a new plugin.

-  Compatibility: Use existing source files as if they were ``.pyi``
   files for extension modules. That gives us dependencies for code that
   installs source code and extension modules.

-  Plugins: Make version information, onefile mode, and onefile cached
   mode indication available in Nuitka Package Configuration, too.

-  Onefile: Warn about using ``tendo.singleton`` in non-cached onefile
   mode.

   Tendo uses the running binary name for locking by default. So it's
   not going to work if that changes for each execution, make the user
   aware of that, so they can use cached mode instead.

-  Reports: Include the micro pass counts and tracing merge statistics
   so we can see the impact of new optimization.

-  Plugins: Allow to specify modes in the Nuitka Package Configuration
   for ``annotations``, ``doc_strings``, and ``asserts``. These overrule
   global configuration, which is often not practical. Some modules may
   require annotations, but for other packages, we will know they are
   fine without them. Simply disabling annotations globally barely
   works. For some modules, removing annotations can give a 30%
   compile-time speedup.

-  Standalone: Added module configuration for Django to find commands
   and load its engine.

-  Allow negative values for --jobs to be relative to the system core
   count so that you can tell Nuitka to use all but two cores with
   ``--jobs=-2`` and need not hardcode your current code count.

-  Python3.12: Annotate libraries that are currently not supported

   We will need to provide our own Python3.12 variant to make them work.

-  Python3.11+: Catch calls to uncompiled function objects with compiled
   code objects. We now raise a ``RuntimeError`` in the bytecode making
   it easier to catch them rather than segfaulting.

Optimization
============

-  Statically optimize constant subscripts of variables with immutable
   constant values.

-  Forward propagate very trusted values for variable references
   enabling a lot more optimization.

-  Python3.8+: Calls of C functions are faster and more compact code
   using vector calls, too.

-  Python3.10+: Mark our compiled types as immutable.

-  Python3.12: Constant returning functions are dealing with immortal
   values only. Makes their usage slightly faster since no reference
   count handling is needed.

-  Python3.10+: Faster attribute descriptor lookups. Have our own
   replacement of ``PyDesc_IsData`` that had become an API call, making
   it very slow on Windows specifically.

-  Avoid using Python API function for determining sequence sizes when
   getting a length size for list creations.

-  Data Composer: More compact and portable Python3 ``int`` (Python2
   ``long``) value representation.

   Rather than fixed native length 8 or 4 bytes, we use variable length
   encoding which for small values uses only a single byte.

   This also avoids using ``struct.pack`` with C types, as we might be
   doing cross platform, so this makes part of the WASI changes
   unnecessary at the same time.

   Large values are also more compact because middle 31-bit portions can
   be less than 4 bytes and save space on average.

-  Data Composer: Store bytecode blob size more efficient and portable,
   too.

-  Prepare having knowledge of ``__prepare__`` result to be dictionaries
   per compile time decisions.

-  Added more hard trust for the ``typing`` module.

   The ``typing.Text`` is a constant too. In debug mode, we now check
   all exports of ``typing`` for constant values. This will allow to
   find missing values sooner in the future.

   Added the other types to be known to exist. That should help
   scalability for types intensive code somewhat by removing error
   handling for them.

-  macOS: Should use static libpython with Anaconda as it works there
   too, and reduces issues with Python3.12 and extension module imports.

-  Standalone: Statically optimize by OS in ``sysconfig``.

   Consequently, standalone distributions can exclude OS-specific
   packages such as ``_aix_support`` and ``_osx_support``.

-  Avoid changing code names for complex call helpers

   The numbering of complex call helper as normally applied to all
   functions are, caused this issue. When part of the code is used from
   the bytecode cache, they never come to exist and the C code of
   modules using them then didn't match.

   This avoids an extra C re-compilation for some modules that were
   using renumbered function the second time around a compilation
   happens. Added in 2.3.10 already.

-  Avoid using C-API when creating ``__path__`` value.

-  Faster indentation of generated code.

Anti-Bloat
==========

-  Add new ``pydoc`` bloat mode to trigger warnings when using it.

-  Recognize usage of ``numpy.distutils`` as ``setuptools`` bloat for
   more direct reporting.

-  Avoid compiling large ``opcua`` modules that generate huge C files
   much like ``asyncua`` package. Added in 2.3.1 already.

-  Avoid ``shiboken2`` and ``shiboken6`` modules from ``matplotlib``
   package when the ``no-qt`` plugin is used. Added in 2.3.6 already.

-  Changes for not using ``pydoc`` and ``distutils`` in ``numpy``
   version 2. Added in 2.3.7 already.

-  Avoid ``numpy`` and ``packaging`` dependencies from ``PIL`` package.

-  Avoid using ``webbrowser`` module from ``pydoc``.

-  Avoid using ``unittest`` in ``keras`` package. Added in 2.3.1
   already.

-  Avoid ``distutils`` from ``_oxs_support`` (used by ``sysconfig``)
   module on macOS.

-  Avoid using ``pydoc`` for ``werkzeug`` package. Fixed in 2.3.10
   already.

-  Avoid using ``pydoc`` for ``site`` module. Fixed in 2.3.10 already.

-  Avoid ``pydoc`` from ``xmlrpc.server``. Fixed in 2.3.10 already.

-  Added ``no_docstrings`` support for numpy2 as well. Fixed in 2.3.10
   already.

-  Avoid ``pydoc`` in ``joblib.memory``.

-  Avoid ``setuptools`` in ``gsplat`` package.

-  Avoid ``dask`` and ``jax`` in ``scipy`` package.

-  Avoid using ``matplotlib`` for ``networkx`` package.

Organizational
==============

-  Python3.12: Added annotations of official support for **Nuitka** PyPI
   package and test runner options that were still missing. Fixed in
   2.3.1 already.

-  UI: Change runner scripts. The ``nuitka3`` is no more. Instead, we
   have ``nuitka2`` where it applies. Also, we now use CMD files rather
   than batch files.

-  UI: Check filenames for data files for illegal paths on the
   respective platforms. Some user errors with data file options become
   more apparent this way.

-  UI: Check spec paths more for illegal paths as well. Also do not
   accept system paths like ``{TEMP}`` and no path separator after it.

-  UI: Handle report writing interrupt with CTRL-C more gracefully. No
   need to present this this as a general problem, rather inform the
   user that he did it.

-  NoGIL: Warn if using a no-GIL Python version, as this mode is not yet
   officially supported by **Nuitka**.

-  Added badges to the ``README.rst`` of **Nuitka** to display package
   support and more. Added in 2.3.1 already.

-  UI: Use the retry decorator when removing directories in general. It
   will be more thorough with properly annotated retries on Windows. For
   the dist folder, mention the running program as a probable cause.

-  Quality: Check ``replacements`` and ``replacements_plain`` Nuitka
   package configuration values.

-  Quality: Catch backlashes in paths provided in Nuitka Package
   Configuration values for ``dest_path``, ``relative_path``, ``dirs``,
   ``raw_dirs`` and ``empty_dirs``.

-  Debugging: Disable pagination in ``gdb`` with the ``--debugger``
   option.

-  PGO: Warn if the PGO binary does not run successfully.

-  UI: The new console mode option is a Windows-specific option now,
   move it to that group.

-  UI: Detect "rye python" on macOS. Added in 2.3.8 already.

-  UI: Be forgiving about release candidates; Ubuntu shipped one in a
   LTS release. Changed in 2.3.8 already.

-  Debugging: Allow fine-grained debug control for immortal checks

   Can use ``--no-debug-immortal-assumptions`` to allow for corrupted
   immortal objects, which might be done by non-Nuitka code and then
   break the debug mode.

-  UI: Avoid leaking compile time Nuitka environment variables to the
   child processes.

   They were primarily visible with ``--run``, but we should avoid it
   for everything.

   For non-Windows, we now recognize if we are the exact re-execution
   and otherwise, reject them.

-  Watch: Delete the existing ``virtualenv`` in case of errors updating
   or upgrading it.

-  Watch: Keep track of Nuitka compiled program exit code in newly added
   result files, too.

-  Watch: Redo compilations in case of previous errors when executing
   the compile program.

-  Quality: Wasn't detecting files to ignore for PyLint on Windows
   properly, also detect crashes of PyLint.

Tests
=====

-  Added test to cover the ``dill-compat`` plugin.

-  macOS: Make actual use of ``ctypes`` in its standalone test to ensure
   correctness on that OS, too.

-  Make compile extension module test work on macOS, too.

-  Avoid using ``2to3`` in our tests since newer Python no longer
   contains it by default, we split up tests with mixed contents into
   two tests instead.

-  Python3.11+: Make large constants test executable for as well. We no
   longer can easily create those values on the fly and output them due
   to security enhancements.

-  Python3.3: Remove support from the test runner as well.

-  Tests: Added construct-based tests for coroutines so we can compare
   their performance as well.

Cleanups
========

-  Make try/finally variable releases through common code. It will allow
   us to apply special exception value trace handling for only those for
   scalability improvements, while also making many re-formulations
   simpler.

-  Avoid using ``anti-bloat`` configuration values ``replacements``
   where ``replacements_plain`` is good enough. A lot of config pre-date
   its addition.

-  Avoid Python3 and Python3.5+ specific Jinja2 modules on versions
   before that, and consequently, avoid warning about the
   ``SyntaxError`` given.

-  Moved code object extraction of ``dill-compat`` plugin from Python
   module template to C code helper for shared usage and better editing.

-  Also call ``va_end`` for standards compliance when using
   ``va_start``. Some C compilers may need that, so we better do it even
   if what we have seen so far doesn't need it.

-  Don't pass main filename to the tree building anymore, and make
   ``nuitka.Options`` functions usage explicit when importing.

-  Change comments that still mentioned Python 3.3 as where a change in
   Python happened since we no longer support this version. Now, we
   consider what's first seen in Python 3.4 is a Python3 change.

-  Cleanup, change Python 3.4 checks to 3.0 checks as Python3.3 is no
   longer supported. Cleans up version checks, as we now treat ``>=3.4``
   either as ``>=3`` or can drop checks entirely.

-  The usual flow of spelling cleanups, this time for C codes.

Summary
=======

This release cycle was a longer than usual, with much new optimization
and package support requiring attention.

For optimization we got quite a few things going, esp. with more forward
propagation, but the big ones for scalability are still all queued up
and things are only prepared.

The 3.13 work was continuing smoothly and seems to be doing fine. We are
still on track for supporting it right after release.

The parts where we try and address WASI prepare cross-compilation, but
we will not aim at it generally immediately, and target our own Nuitka
standalone backend Python that is supposed to be added in coming
releases.

********************
 Nuitka Release 2.3
********************

This release bumps the long-awaited 3.12 support to a complete level.
Now, Nuitka behaves identically to CPython 3.12 for the most part.

In terms of bug fixes, it's also huge. Especially for Unicode paths and
software with Unicode extension module names and Unicode program names,
and even non-UTF8 code names, there have been massive amounts of
improvements.

.. contents:: Table of Contents
   :depth: 1
   :local:
   :class: page-toc

Bug Fixes
=========

-  Standalone: Added support for ``python-magic-bin`` package. Fixed in
   2.2.1 already.

-  Fix: The cache directory creation could fail when multiple
   compilations started simultaneously. Fixed in 2.2.1 already.

-  macOS: For ``arm64`` builds, DLLs can also have an architecture
   dependent suffix; check that as well. Makes the ``soundfile``
   dependency scan work. Fixed in 2.2.1 already.

-  Fix: Modules where lazy loaders handling adds hard imports when a
   module is first processed did not affect the current module,
   potentially causing it not to resolve hidden imports. Fixed in 2.2.1
   already.

-  macOS: The use of ``libomp`` in ``numba`` needs to cause the
   extension module not to be included and not to look elsewhere. Fixed
   in 2.2.1 already.

-  Python3.6+: Fix, added support for keyword arguments of
   ``ModuleNotFoundError``. Fixed in 2.2.1 already.

-  macOS: Detect more versioned DLLs and ``arm64`` specific filenames.
   Fixed in 2.2.1 already.

-  Fix, was not annotating exception exit when converting an import to a
   hard submodule import. Fixed in 2.2.2 already.

-  Fix, branches that became empty can still have traces that need to be
   merged.

   Otherwise, usages outside the branch will not see propagated
   assignment statements. As a result, these falsely became unassigned
   instead. Fixed in 2.2.2 already.

-  Windows: Fix, uninstalled self-compiled Python didn't have proper
   installation prefix added for DLL scan, resulting in runtime DLLs not
   picked up from there. Fixed in 2.2.2 already.

-  Standalone: Added support for newer ``PySide6`` version 6.7. It
   needed correction on macOS and has a new data file type. Fixed in
   2.2.3 already.

-  Standalone: Complete support for ``pyocd`` package. Fixed in 2.2.3
   already.

-  Module: Fix, the created ``.pyi`` files were incomplete.

   The list of imported modules created in the finalization step was
   incomplete, we now go over the actual done modules and mark all
   non-included modules as dependencies.

-  Scons: Fix, need to avoid using Unicode paths towards the linker on
   Windows. Instead, use a temporary output filename and rename it to
   the actual filename after Scons has completed.

-  Windows: Avoid passing Unicode paths to the dependency walker on
   Windows, as it cannot handle those. Also, the temporary filenames in
   the build folder must be in short paths, as it cannot handle them in
   case that is a Unicode path.

-  Scons: For ``ccache`` on Windows, the log filename must be a short
   path too, if the build folder is a Unicode path.

-  Windows: Make sure the Scons build executes inside a short path as
   well, so that a potential Unicode path is visible to the C compiler
   when resolving the current directory.

-  Windows: The encoding of Unicode paths for accelerated mode values of
   ``__file__`` was not making sure that hex sequences were correctly
   terminated, so in some cases, it produced ambiguous C literals.

-  Windows: Execute binaries created with ``--windows-uac-admin`` with
   and ``--run`` options with proper UAC prompt.

-  Fix, need to allow for non-UTF8 Unicode in variable names, function
   names, class names, and method names.

-  Python3.10+: Fix, ``match`` statements that captured the rest of
   mapping checks were not working yet.

   .. code:: python

      match value:
         case {"key1": 5, **rest}:
            ... # rest was not assigned here

-  Windows: When deleting build folders, make sure the retries leading
   to a complete deletion always.

-  Python2: Fix, could crash with non-``unicode`` program paths on
   Windows.

-  Avoid giving ``SyntaxWarning`` from reading source code

   For example, the standard ``site`` module of Python 3.12 gives
   warnings about illegal escape sequences that nobody cares about
   apparently.

-  Fix, the ``matplotlib`` warnings by ``options-nanny`` were still
   given even if the ``no-qt`` plugin was used, since the variable name
   referenced there was not actually set yet by that plugin.

-  Windows: Fix, when using the uninstalled self-compiled Python, we
   need ``python.exe`` to find DLL dependencies. Otherwise it doesn't
   locate the MSVC runtime and Python DLL properly.

-  Standalone: Added support for ``freetype`` package.

New Features
============

-  Support for Python 3.12 is finally there. We focused on scalability
   first and because we did things the correct way immediately, rather
   than rushing to get it working and improving only later.

   As a result, the correctness and performance of **Nuitka** with
   previous Python releases are improved as well.

   Some things got delayed, though. We need to do more work to take
   advantage of other core changes. Concerning exceptions normalized at
   creation time, the created module code doesn't yet take advantage.
   Also, more efficient two-digit long handling is possible with Python
   3.12, but not implemented. It will take more time before we have
   these changes completed.

-  Experimental support for Python 3.13 beta 1 is also there, and
   potentially surprising, but we will try and follow its release cycle
   closely and aim to support it at the time of release.

   **Nuitka** has followed all of its core changes so far, and basic
   tests are passing; the accelerated, module, standalone, and onefile
   modes all work as expected. The only thing delayed is the uncompiled
   generator integration, where we need to replicate the exact CPython
   behavior. We need to have perfect integration only for working with
   the ``asyncio`` loop, so we wait with it until release candidates
   appear.

-  Plugins: Added support to include directories entirely unchanged by
   adding ``raw_dir`` values for ``data-files`` section, see .

-  UI: The new command line option ``--include-raw-dir`` was added to
   allow including directories entirely unchanged.

-  Module: Added support for creating modules with Unicode names. Needs
   a different DLL entry function name and to make use of two-phase
   initialization for the created extension module.

-  Added support for OpenBSD standalone mode.

Optimization
============

-  Python3: Avoid API calls for allocators

   Most effective with Python 3.11 or higher but also many other types
   like ``bytes``, ``dict`` keys, ``float``, and ``list`` objects are
   faster to create with all Python3 versions.

-  Python3.5+: Directly use the **Python** allocator functions for
   object creation, avoiding the DLL API calls. The coverage is complete
   with Python3.11 or higher, but many object types like ``float``,
   ``dict``, ``list``, ``bytes`` benefit even before that version.

-  Python3: Faster creation of ``StopIteration`` objects.

   With Python 3.12, the object is created directly and set as the
   current exception without normalization checks.

   We also added a new specialized function to create the exception
   object and populate it directly, avoiding the overhead of calling of
   the ``StopIteration`` type.

-  Python3.10+: When accessing freelists, we were not passing for
   ``tstate`` but locally getting the interpreter object, which can be
   slower by a few percent in some configurations. We now use the free
   lists more efficient with ``tuple``, ``list``, and ``dict`` objects.

-  Python3.8+: Call uncompiled functions via vector calls.

   We avoid an API call that ends up being slower than using the same
   function via the vector call directly.

-  Python3.4+: Avoid using ``_PyObject_LengthHint`` API calls in
   ``list.extend`` and have our variant that is faster to call.

-  Added specialization for ``os.path.normpath``. We might benefit from
   compile time analysis of it once we want to detect file accesses.

-  Avoid using module constants accessor for global constant values

   For example, with ``()``, we used the module-level accessor for no
   reason, as it is already available as a global value. As a result,
   constant blobs shrink, and the compiled code becomes slightly smaller
   , too.

-  Anti-Bloat: Avoid using ``dask`` from the ``sparse`` module. Added in
   2.2.2 already.

Organizational
==============

-  UI: Major change in console handling.

   Compiled programs on Windows now have a third mode, besides console
   or not. You can now create GUI applications that attach to an
   available console and output there.

   The new option ``--console`` controls this and allows to enforce
   console with the ``force`` value and disable using it with the
   ``disable`` value, the ``attach`` value activates the new behavior.

   .. note::

      Redirection of outputs to a file in ``attach`` mode only works if
      it is launched correctly, for example, interactively in a shell,
      but some forms of invocation will not work; prominently,
      ``subprocess.call`` without inheritable outputs will still output
      to a terminal.

   On macOS, the distinction doesn't exist anymore; technically it
   wasn't valid for a while already; you need to use bundles for
   non-console applications, though, by default otherwise a console is
   forced by macOS itself.

-  Detect ``patchelf`` usage in buggy version ``0.18.0`` and ask the
   user to upgrade or downgrade it, as this specific version is known to
   be broken.

-  UI: Make clear that the ``--nofollow-import-to`` option accepts
   patters.

-  UI: Added warning for module mode and usage of the options to force
   outputs as they don't have any effect.

-  UI: Check the success of Scons in creating the expected binary
   immediately after running it and not only once we reach
   post-processing.

-  UI: Detect empty user package configuration files

-  UI: Do not output module ``ast`` when a plugin reports an error for
   the module, for example, a forbidden import.

-  Actions: Update from deprecated action versions to the latest
   versions.

Tests
=====

-  Use :ref:`Nuitka Project Options <nuitka-project-options>` for the
   user plugin test rather than passing by environment variables to the
   test runner.

-  Added a new search mode, ``skip``, to complement ``resume`` which
   resumes right after the last test ``resume`` stopped on. We can use
   that while support for a Python version is not complete.

Cleanups
========

-  Solved a TODO about using unified code for setting the
   ``StopIteration``, coroutines, generators, and asyncgen used to be
   different.

-  Unified how the binary result filename is passed to Scons for modules
   and executables to use the same ``result_exe`` key.

Summary
=======

This release marks a huge step in catching up with compatibility of
Python. After being late with 3.12 support, we will now be early with
3.13 support if all goes well.

The many Unicode support related changes also enhanced Nuitka to
generate 2 phase loading extension modules, which also will be needed
for sub-interpreter support later on.

From here on, we need to re-visit compatibility. A few more obscured
3.10 features are missing, the 3.11 compatibility is not yet complete,
and we need to take advantage of the new caching possibilities to
enhance performance for example with attribute lookups to where it can
be with the core changes there.

For the coming releases until 3.13 is released, we hope to focus on
scalability a lot more and get a much needed big improvement there, and
complete these other tasks on the side.

********************
 Nuitka Release 2.2
********************

This release focused on compatibility and significant optimization
progress for loops, such as list operations within. The main line of
change is to be able to support Python 3.12 in the next release.

Bug Fixes
=========

-  Standalone: Added support for ``pypdfium2`` package. Fixed in 2.1.1
   already.

-  Standalone: Make ``cefpython3`` work on Linux. Fixed in 2.1.1
   already.

-  ArchLinux: Added platform linker option to be usable with their
   current Arch Python package. Fixed in 2.1.1 already.

-  Fix, ``ctypes.CDLL`` optimization used a misspelled argument name for
   ``use_last_error``, such that keyword argument calls were statically
   optimized into ``TypeError`` at compile-time. Fixed in 2.1.1 already.

-  Fix, ``list.insert`` was not properly annotating exceptions. Raises
   by producing the inserted value raised or the index was not annotated
   and, therefore, could fail to be caught locally. Fixed in 2.1.1
   already.

-  Standalone: Added support for ``selenium`` package. Fixed in 2.1.2
   already.

-  Standalone: Added support for ``hydra`` package. Fixed in 2.1.2
   already.

-  Standalone: Updated ``dotenv`` workaround for newer version. Fixed in
   2.1.3 already.

-  Fix, **PySide6** slots failed to be moved between threads. For that
   we need to make function renames visible in the owning class as well.
   Fixed in 2.1.3 already.

-  Standalone: Added support for ``win32com.server.register``. Fixed in
   2.1.3 already.

-  Standalone: Handle "string" import errors of ``uvicorn`` gracefully.
   Fixed in 2.1.3 already.

-  Fix, the ``dill-compat`` plugin needs also needs to expose the
   compiled type names as built-ins for the ``pickle`` module to find
   them.

-  Standalone: Added support for ``gruut`` package. Fixed in 2.1.3
   already.

-  Standalone: Added support for newer ``toga`` to also include
   ``toga_winforms`` metadata. Fixed in 2.1.3 already.

-  Standalone: Added support for newer ``tensorflow`` package. Fixed in
   2.1.4 already.

-  Standalone: Fix, ``matplotlib`` needs to emit a dependency on the
   backend to be included. Otherwise it could be missing at run-time in
   some cases. Fixed in 2.1.4 already.

-  Onefile: Respect ``XDG_CACHE_HOME`` variable on non-Windows
   platforms. Some users might configure that to not to be ``~/.cache``,
   respect that. Fixed in 2.1.4 already.

-  Python2: Some cases of ``list.insert`` were not properly handling all
   index types. Fixed in 2.1.4 already.

-  Fix, optimized ``list.remove`` failed to handle tuple arguments
   properly. Removing tuple values from lists could cause errors. Fixed
   in 2.1.4 already.

-  Standalone: Added missing implicit dependencies for
   ``pyarrow.datasets``. Fixed in 2.1.4 already.

-  Standalone: Added support for ``dask.dataframe`` module. Fixed in
   2.1.4 already.

-  Standalone: Added DLLs for ``tensorrt_libs`` package. Fixed in 2.1.4
   already.

-  Standalone: Added missing metadata of ``numpy`` for ``xarray``
   package. Fixed in 2.1.4 already.

-  Standalone: Added support for newer ``scipy``. Fixed in 2.1.5
   already.

-  Standalone: Fix, older ``gcc`` could give warning about C code to
   work with ``PYTHONPATH`` which caused build errors on older systems.
   Fixed in 2.1.5 already.

-  Fix, ``locals`` representing nodes could not be cloned, and as a
   result, some code re-formulations failed to compile in ``try``
   constructs. Fixed in 2.1.5 already.

-  Standalone: Added data files for ``names`` package. Fixed in 2.1.5
   already.

-  Standalone: Added data files for ``randomname`` package. Fixed in
   2.1.5 already.

-  Standalone: Fix, the standalone standard library scan was not fully
   ignoring git folders, subfolders were still looked at and could cause
   issues. Fixed in 2.1.5 already.

-  Standalone: Added support for newer ``transformers``. Fixed in 2.1.5
   already.

-  Standalone: Add support for newer ``bitsandbytes``. Fixed in 2.1.5
   already.

-  Scons: Fix, when locating binaries, do not use directories but only
   files.

   A directory on ``PATH`` that was named ``gcc`` could be mistaken to
   be a ``gcc`` binary causing errors. Fixed in 2.1.6 already.

-  Windows: Fix, by default, scan only for ``.bin`` and ``.exe``
   binaries for Nuitka Package Configuration EXE dependency patterns.
   This was the intended value, but it had not taken effect yet. Fixed
   in 2.1.6 already.

-  Fix, the ``__compiled__.containing_dir`` should be an absolute path.
   For it to be usable after a change of directory is done by the
   program that is required. Fixed in 2.1.6 already.

-  Standalone: Added support for more parts of ``networkx`` package.
   Fixed in 2.1.6 already.

-  Windows: Fix working with UNC paths and re-parse points at compile
   time.

   Now Nuitka should work with mapped and even unmapped to drive paths
   like ``\\some-hostname\unc-test`` as they are common in some VM
   setups.

-  Windows: Make sure the download path is an external use path in scons
   as well, otherwise the home directory could be an unusable path for
   MinGW64, causing it not to find files.

-  Standalone: Added missing dependency of ``sspilib`` that prevented
   ``requests-ntlm`` from working on Windows.

-  Python3.5+: Add support for using dictionary un-packings in class
   declarations. That is a rarely used in actual Python code, but was
   found missing by tests recently.

-  Python3.11: Fix, code objects ``co_qualname`` attribute was not
   actually the qualified name, but the same as ``co_name`` only.

-  Anaconda: Fix, must not consider the Anaconda ``lib`` directory as a
   system directory, because then those DLLs that are not included.

-  Fix, cannot trust dynamic hard modules as much otherwise,
   ``huggingface_hub.utils.tqdm`` ended up being a module and not the
   class it's supposed to be.

-  macOS: Fix, on newer macOS the ``libc++`` and ``libz`` DLLs cannot be
   found anymore, we need to ignore that actively as our code insists on
   full resolution to catch bugs.

-  Fix, support for newer ``zaber_motion`` was not really working.

-  Standalone: Added required data files for ``pyviz_comms``.

-  Standalone: Added required data files for ``panel`` package.

-  Standalone: Added required data files for ``bokeh`` package.

-  Standalone: Fixup ``scipy`` for Anaconda.

-  Fix, need to make parent module usages more explicit.

   Otherwise, plugin mechanisms like ``no-follow`` from a parent module
   cannot affect its child modules, as they can end up being followed to
   only after them.

-  Fix, the ``dill-compat`` plugin in module mode cannot assume the main
   module name to be the one from compile time, need to look the actual
   one up at runtime.

New Features
============

-  Added experimental support for Python 3.12, this is passing basic
   tests, but known to crash a lot at run-time still, you are
   recommended to use pre-releases of Nuitka, as official support is not
   going to happen before 2.3 release.

-  Standalone: Added support for ``tensorflow.function`` JIT

   With preserved source code of decorated functions and we can provide
   it at run-time to ``tensorflow`` JIT so it can do its tracing
   executions.

-  For Nuitka Package Configuration, we now have ``change_class``
   similar to ``change_function`` to replace a full class definition
   with something else, this can be used to modify classes to become
   stubs or even unusable.

-  For the experimental ``@pyqtSlot`` decorator, we also should handle
   the ``@asyncSlot`` the same way. Added in 2.1.1 already.

-  Added new kind of warning of ``plugin`` category and use it in the
   Nuitka Package Configuration to inform ``matplotlib`` users to select
   a GUI backend via plugin selection. Added in 2.1.4 already.

-  Zig: Added support for ``zig`` as CC value. Due to it not supporting
   C11 fully yet, we need to use the C++ workaround and cannot compile
   for Python 3.11 or higher yet.

-  For the ``__compiled__`` value, we now have a ``__compiled__.main``
   that is the name of the compiled module. For modules, **Nuitka**
   determines this at run time; in other modes, it is the name of the
   main module.

Optimization
============

-  Use ``set`` specific API in contains tests, rather than generic
   sequence one.

-  Lower ``value in something`` tests for known ``set`` and ``list``
   values to use ``frozenset`` and ``tuple`` respectively.

-  Recognize exact type shapes of loop variables where possible. This
   enables appends to list to be optimized to their dedicated nodes
   among other things, with those often being a lot faster than generic
   code. This speeds up e.g. list ``append`` tests by a significant
   amount.

-  Optimization: Have dedicated helper for ``list.remove``, such that it
   is not using a Python DLL call where that is slow.

-  ArchLinux: Enable static libpython by default, it is usable indeed.
   Added in 2.1.2 already.

-  Anti-Bloat: Avoid ``unittest`` usage in ``antlr`` package.

-  Anti-Bloat: Avoid ``IPython`` in ``celery`` package. Added in 2.1.2
   already.

-  Anti-Bloat: Avoid using ``setuptools`` in ``transformers`` package
   for more modules. Added in 2.1.3 already.

-  Anti-Bloat: Avoid testing packages for newer ``tensorflow`` package
   as well. Added in 2.1.4 already.

-  Optimization: Avoid recompiling ``azure`` package which is not
   performance relevant. Added in 2.1.4 already.

-  Avoid packages owned by Nuitka plugins in ``matploblib`` backends
   unless the corresponding plugin is actually active. Added in 2.1.4
   already.

-  Anti-Bloat: Avoid ``setuptools`` in ``deepspeed`` package. Added in
   2.1.4 already.

-  Anti-Bloat: Avoid ``setuptools`` in ``transformers`` package. Added
   in 2.1.4 already.

-  Anti-Bloat: Avoid ``scipy`` usage causing ``torch`` or ``cupy``
   usage. Added in 2.1.4 already.

-  Anti-Bloat: Recognize ``keras`` testing modules as ``unittest``
   bloat.

-  Faster code generation due to enhancements in how identifiers are
   cached for module names and the indentation codes.

-  Optimization: Handle ``no_docstrings`` issue for ``torio`` package.

-  Anti-Bloat: Avoid ``IPython`` from ``imgui_bundle`` package.

-  Anti-Bloat: Remove testing module usage when ``dask`` is used.

-  Anti-Bloat: Avoid ``unitest`` usage in ``tf_keras`` package as well.

-  Anti-Bloat: Avoid ``IPython`` from ``bokeh`` package.

Organizational
==============

-  UI: Catch conflicts between data files and EXE/DLLs/extension module
   filenames. Previously, you could overwrite binaries with data files,
   but that is now rejected as an explicit error.

-  Onefile: Avoid using the program name without suffix inside the dist
   folder, as that avoids collisions with data file directories of the
   same name, e.g., if the package and main binary have the same name,
   they would clash previously, but adding a ``.bin`` suffix to the
   binary avoids that entirely.

-  UI: Don't force ``{VERSION}`` in specs to be resolved to four digits.

   That made it hard for users, who will be surprised to see ``1.0``
   become ``1.0.0.0`` when that is only needed for Windows version
   information really.

-  UI: Catch wrong values for ``--jobs`` value sooner, negative and
   non-integer values error exit immediately. Added in 2.1.1 already.

-  UI: Nicer usage name when invoked with ``python -m nuitka``

   The recommended form of invocation of Nuitka should not have an ugly
   invocation reference mentioning ``__main__.py`` instead put the
   ``python -m nuitka`` notion there.

-  UI: Reorder options for the plugins group to be more readable.

-  Plugins: Remove obsolete plugins from standard plugin documentation.
   Removed in 2.1.4 already.

-  UI: The Windows release was coming from the compiling **Python** and
   as such wrong, for example, **Windows 11** always showed up as
   **Windows 10**, and some older versions of **Python** didn't know
   Windows 10, yet, so this could be confusing in issue analysis.

-  UI: Do not warn about static libpython for Python debug mode
   compilation. It is misleading as often it doesn't work for that
   configuration, and it's only a distraction since debugging Python
   reference counts is not about performance. Changed in 2.1.4 already.

-  UI: Catch newlines in spec values. They break code C code generation
   potentially; they also are likely copy&paste mistakes that won't do
   what the user expects. Added in 2.1.4 already.

-  Quality: Updated to the latest version of black.

-  Quality: Fix, ``isort`` and ``black`` can corrupt outputs, catch
   that.

-  Debugging: Generate Scons debug script

   It can serve to quickly re-execute a Scons compilation without
   re-executing Nuitka again. This is best used where there is no Python
   level change but only C changes and no expectation of producing a
   usable result.

   Because no post-processing is applied, and as a consequence this is
   not usable to produce binaries that work. In the future, we might
   expand this to be able to run post-processing still.

-  Debugging: Disabling all freelists is now honored for more code,
   tuples and empty dictionaries as well.

-  UI: Add macOS version to help output, which is sometimes vital for
   issue analysis.

-  Reports: Add the OS release to reports as well.

-  Reports: Exclude parent path imports from compilation reports for
   module usages that are found and end up not being excluded.

-  Watch: Reporting more problems, catching more errors, and adding the
   ability to create PRs from changes. However, it does not yet do it
   automatically.

-  Visual Code: Have plugins C files in the include path as well.

Tests
=====

-  Tests: Fix, cannot assume ``setuptools`` to be installed, some RPM
   based systems don't have it.

-  Run commercial code signing test only on Windows.

-  Allow for standalone testing file access to the Azure agent folders.
   For tests on Azure, it's like the home directory.

-  Make sure optimization tests are named to make it clear that they are
   tests.

Cleanups
========

-  Remove useless ``--execute-with-pythonpath`` option, we don't use
   that anymore at all.

Summary
=======

The JIT mechanism added for ``tensorflow`` should be possible to
generalize and will be applied to other JITs, like ``numba`` and others
in the future as well.

The road to Python 3.12 is not fully complete, but the end feels closer
now, and the subsequent release hopefully will add the official support
for it.

********************
 Nuitka Release 2.1
********************

This release had focus on new features and new optimization. There is a
also a large amount of compatibility with things newly added to support
anti-bloat better, and workaround problems with newer package versions
that would otherwise need source code at run-time.

Bug Fixes
=========

-  Windows: Using older MSVC before 14.3 was not working anymore. Fixed
   in 2.0.1 already.

-  Compatibility: The ``dill-compat`` plugin didn't work for functions
   with closure variables taken. Fixed in 2.0.1 already.

   .. code:: python

      def get_local_closure(b):
        def _local_multiply(x, y):
          return x * y + b
        return _local_multiply

      fn = get_local_closure(1)
      fn2 = dill.loads(dill.dumps(fn))
      print(fn2(2, 3))

-  Windows: Fix, sometimes ``kernel32.dll`` is actually reported as a
   dependency, remove assertion against that. Fixed in 2.0.1 already.

-  UI: The help output for ``--output-filename`` was not formatted
   properly. Fixed in 2.0.1 already.

-  Standalone: Added support for the ``scapy`` package. Fixed in 2.0.2
   already.

-  Standalone: Added ``PonyORM`` implicit dependencies. Fixed in 2.0.2
   already.

-  Standalone: Added support for ``cryptoauthlib``, ``betterproto``,
   ``tracerite``, ``sklearn.util``, and ``qt_material`` packages. Fixed
   in 2.0.2 already.

-  Standalone: Added missing data file for ``scipy`` package. Fixed in
   2.0.2 already.

-  Standalone: Added missing DLLs for ``speech_recognition`` package.
   Fixed in 2.0.2 already.

-  Standalone: Added missing DLL for ``gmsh`` package. Fixed in 2.0.2
   already.

-  UI: Using reporting path in macOS dependency scan error message,
   otherwise these contain home directory paths for no good reason.
   Fixed in 2.0.2 already.

-  UI: Fix, could crash when compiling directories with trailing slashes
   used. At least on Windows, this happened for the "/" slash value.
   Fixed in 2.0.2 already.

-  Module: Fix, convenience option ``--run`` was not considering
   ``--output-dir`` directory to load the result module. Without this,
   the check for un-replaced module was always triggering for module
   source in current directory, despite doing the right thing and
   putting it elsewhere. Fixed in 2.0.2 already.

-  Python2: Avoid values for ``__file__`` of modules that are unicode
   and solve a TODO that restores consistency over modules mode
   ``__file__`` values. Fixed in 2.0.2 already.

-  Windows: Fix, short paths with and without dir name cached wrongly,
   which could lead to shorted paths even where not asked for them.
   Fixed in 2.0.2 already.

-  Fix, comparing list values that changed could segfault. This is a bug
   fix Python did, that we didn't follow yet and that became apparent
   after using our dedicated list helpers more often. Fixed in 2.0.2
   already.

-  Standalone: Added support for ``tiktoken`` package. Fixed in 2.0.2
   already.

-  Standalone: Fix, namespace packages had wrong runtime ``__path__``
   value. Fixed in 2.0.2 already.

-  Python3.11: Fix, was using tuples from freelist of the wrong size

   -  CPython changed the index for the size, to not use zero, which was
      wasteful when introduced with 3.10, but to ``size-1`` but we did
      not follow that and then used a tuple one bit larger than
      necessary.

   -  As a result, code producing a lot short living tuples could end up
      creating new ones over and over, causing bad memory allocations
      and slow performance.

   Fixed in 2.0.2 already.

-  macOS: Fix, need to allow non-existent and versioned dependencies of
   DLLs to themselves. Fixed in 2.0.2 already.

-  Windows: Fix PGO (Profile Guided Optimization) build errors with
   MinGW64, this feature is not yet ready for general use, but these
   errors shouldn't happen. Fixed in 2.0.2 already.

-  Plugins: Fix, do not load ``importlib_metadata`` unless really
   necessary.

   The ``pkg_resources`` plugin used to load it, and that then had
   harmful effects for our handling of distribution information in some
   configurations. Fixed in 2.0.3 already.

-  Plugins: Avoid warnings from plugin evaluated code, it could happen
   that a ``UserWarning`` would be displayed during compilation. Fixed
   in 2.0.3 already.

-  Fix, loading pickles with compiled functions in module mode was not
   working. Fixed in 2.0.3 already.

-  Standalone: Added data files for ``h2o`` package. Fixed in 2.0.3
   already.

-  Fix, variable assignment from variables that started to raise were
   not recognized.

   When a variable assignment from a variable became a raise expression,
   that wasn't caught and propagated as it should have been. Fixed in
   2.0.3 already.

-  Make the ``NUITKA_PYTHONPATH`` usage more robust. Fixed in 2.0.3
   already.

-  Fix, PySide2/6 argument name for slot connection and disconnect
   should be ``slot``, wasn't working with keyword argument calls. Fixed
   in 2.0.3 already.

-  Standalone: Added support for ``paddle`` and ``paddleocr`` packages.
   Fixed in 2.0.4 already.

-  Standalone: Added support for ``diatheke``. Fixed in 2.0.4 already.

-  Standalone: Added support for ``zaber-motion`` package. Fixed in
   2.0.4 already.

-  Standalone: Added support for ``plyer`` package. Fixed in 2.0.4
   already.

-  Fix, added handling of ``OSError`` for metadata read, otherwise
   corrupt packages can have Nuitka crashing. Fixed in 2.0.4 already.

-  Fix, need to annotate potential exception exit when making a fixed
   import from hard module attribute. Fixed in 2.0.4 already.

-  Fix, didn't consider Nuitka project options with ``--main`` and
   ``--script-path``. This is of course the only way Nuitka-Action does
   call it, so they didn't work there at all. Fixed in 2.0.4 already.

-  Scons: Fix, need to close progress bar when about to error exit.
   Otherwise error outputs will be garbled by incomplete progress bar.
   Fixed in 2.0.4 already.

-  Fix, need to convert relative from imports to hard imports too, or
   else packages needed to be followed are not included. Fixed in 2.0.5
   already.

-  Standalone: Added ``pygame_menu`` data files. Fixed in 2.0.6 already.

-  Windows: Fix, wasn't working when compiling on network mounted drive
   letters. Fixed in 2.0.6 already.

-  Fix, the ``.pyi`` parser was crashing on some comments with a leading
   ``from`` in the line, recognize these better. Fixed in 2.0.6 already.

-  Actions: Fix, some yaml configs could fail to load plugins. Fixed in
   2.0.6 already.

-  Standalone: Added support for newer ``torch`` packages that otherwise
   require source code.

-  Fix, inline copies of ``tqdm`` etc. left sub-modules behind, removing
   only the top level ``sys.modules`` entry may not be enough.

New Features
============

-  Plugins: Added support for ``constants`` in Nuitka package
   configurations. We can now using ``when`` clauses, define variable
   values to be defined, e.g. to specify the DLL suffix, or the DLL
   path, based on platform dependent properties.

-  Plugins: Make ``relative_path``, ``suffix``, ``prefix`` in DLL Nuitka
   package configurations allowed to be an expression rather than just a
   constant value.

-  Plugins: Make not only booleans related to the python version
   available, but also strings ``python_version_str`` and
   ``python_version_full_str``, to use them when constructing e.g. DLL
   paths in Nuitka Package Configuration.

-  Plugins: Added helper function ``iterate_modules`` for producing the
   submodules of a given package, for using in expressions of Nuitka
   package configuration.

-  macOS: Added support for Tcl/Tk detection on Homebrew Python.

-  Added ``module`` attribute to ``__compiled__`` values

   So far it was impossible to distinguish non-standalone, i.e.
   accelerated mode and module compilation by looking at the
   ``__compiled__`` attribute, so we add an indicator for module mode
   that closes this gap.

-  Plugins: Added ``appdirs`` and ``importlib`` for use in Nuitka
   package config expressions.

-  Plugins: Added ability to specify modules to not follow when a module
   is used. This ``nofollow`` configuration is for rare use cases only.

-  Plugins: Added values ``extension_std_suffix`` and
   ``extension_suffix`` for use in expressions, to e.g. construct DLL
   suffix patterns from it.

-  UI: Added more control over caching with per cache category
   environment variables, as `documented in the User Manual.
   <https://nuitka.net/doc/user-manual.html#control-where-caches-live>`_.

-  Plugins: Added support for reporting module detections

   The ``delvewheel`` plugin now puts the version of that packaging tool
   used by a particular module in the report rather than tracing it to
   the user, that in the normal case won't care. This is more for
   debugging purposes of Nuitka.

Optimization
============

-  Scalability: Do not make loop analysis at all for very trusted value
   traces, their point is to not change, and waiting for that to be
   confirmed has no point.

-  Use very trusted value traces in functions not just as mere assign
   traces or else expected optimization will not be done on them in many
   cases. With this a lot more cases of hard values are optimized
   leading also to generally more compact and correct results in terms
   of imports, metadata, code avoided on the wrong OS, etc.

-  Scalability: When specializing assignments, make sure to have the
   proper value trace immediately.

   When changing to a hard value, the value trace was still an assign
   trace and not very trusted for one for micro pass of the module.

   This had the effect to need one more micro pass to get to benefiting
   of the unescapable nature of those values, which meant more micro
   passes than necessary and those being more complex due to escaped
   traces, and therefore taking longer for affected modules.

-  Scalability: The code trying avoid merge traces of merge traces, and
   to instead flatten merge traces was only handling part of these
   correctly, and correcting it reduced optimization time for some
   functions from infinite to instant. Less memory usage should also
   come out of this, even where this was not affecting compile time as
   much. Added in 2.0.1 already.

-  Scalability: Some codes that checked for variables were testing for
   temporary variable and normal variable both one after another, making
   some optimization steps and code generation slower than necessary due
   to the extra calls.

-  Scalability: A variable assignment from variable that were later
   recognized to become a raise was not recognized as such, and this
   then wasn't caught and propagated as it should, preventing more
   optimization of the affected code. Make sure to convert more directly
   when observing things to change, rather than doing it one pass later.

-  The fix proper reuse of tuples released to the freelist with matching
   sizes causes less memory usage and faster performance for the 3.11
   version. Added in 2.0.2 already.

-  Statically optimize ``sys.exit`` into exception raise of
   ``SystemExit``.

   This should make a bunch of dead code obvious to Nuitka, it can now
   tell this aborts execution of a branch, potentially eliminating
   imports, etc.

-  macOS: Enable python static link library for Homebrew too. Added in
   2.0.1 already. Added in 2.0.3 already.

-  Avoid compiling bloated module namespace of ``altair`` package. Added
   in 2.0.3 already.

-  Anti-Bloat: Avoid including ``kubernetes`` for ``tensorflow`` unless
   used otherwise. Added in 2.0.3 already.

-  Anti-Bloat: Avoid including setuptools for ``tqdm``. Added in 2.0.3
   already.

-  Anti-Bloat: Avoid ``IPython`` in ``fire`` package. Added in 2.0.3
   already.

-  Anti-Bloat: Avoid including ``Cython`` for ``pydantic`` package.
   Added in 2.0.3 already.

-  Anti-Bloat: Changes to avoid ``triton`` in newer ``torch`` as well.
   Added in 2.0.5 already.

-  Anti-Bloat: Avoid ``setuptools`` via ``setuptools_scm`` in
   ``pyarrow``.

-  Anti-Bloat: Made more packages equivalent to using ``setuptools``
   which we want to avoid, all of ``Cython``, ``cython``, ``pyximport``,
   ``paddle.utils.cpp_extension``, ``torch.utils.cpp_extension`` were
   added for better reports of the actual causes.

Organizational
==============

-  Moved the changelog of Nuitka to the website, just point to there
   from Nuitka repo.

-  UI: Proper error message from Nuitka when scons build fails with a
   detail mnemonic page. Read more on for detailed information.

-  Windows: Reject all MinGW64 that are not are not the ``WinLibs`` that
   Nuitka itself downloaded. As these packages break very easily, we
   need to control if it's a working set of ``ccache``, ``make``,
   ``binutils`` and gcc with all the necessary workarounds and features
   like ``LTO`` working on Windows properly.

-  Quality: Added auto-format of PNG and JPEG images. This aims at
   making it simpler to add images to our repositories, esp. Nuitka
   Website. This now makes ``optipng`` and ``jpegoptim`` calls as
   necessary. Previously this was manual steps for the website to be
   applied.

-  User Manual: Be more clear about compiler version needs on Windows
   for Python 3.11.

-  User Manual: Added examples for error message with low C compiler
   memory, such that maybe they can be found via search by users.

-  User Manual: Removed sections that are unnecessary or better
   maintained as separate pages on the website.

-  Quality: Avoid empty ``no-auto-follow`` values, for silently ignoring
   it there is a dedicated string ``ignore`` that must be used.

-  Quality: Enforce normalized paths for ``dest_path`` and
   ``relative_path``. Users were uncertain if a leading dot made sense,
   but we now disallow it for clarity.

-  Quality: Check more keys with expressions for syntax errors, to catch
   these mistakes in configuration sooner.

-  Quality: Scanning through all files with the auto-format tool should
   now be faster, and CPython test suite directories (test submodules)
   if present are ignored.

-  Release: Remove month from manpage generation, that's only noise in
   diffs.

-  Removed digital art folders, these were only making checkouts larger
   for no good reason. We will have better ones on the website in the
   future.

-  Scons: Allow C warnings when compiling for running in debugger
   automatically.

-  UI: The macOS app bundle option is not experimental at all. This has
   been untrue for years now, remove that cautioning.

-  macOS: Discontinue support for PyQt6.

   With newer PyQt6 we would have to package frameworks properly, and we
   don't have that yet and it will be a lot of developer time to get it.

   Instead point people to PySide6 which is the better choice and is
   perfectly supported by Qt company and Nuitka.

-  Removed version numbering, month of creation, etc. from the man pages
   generated.

-  Moved ``Credits.rst`` file to be on the website and maintain it there
   rather than syncing of from the Nuitka repository.

-  Bumped copyright year and split the license text such that it is now
   at the bottom of the files rather than eating up the first page, this
   is aimed at making the code more readable.

Cleanups
========

-  With ``sys.exit`` being optimized, we were able to make our trick to
   avoid following ``nuitka`` because of accidentally finding the
   ``setup`` as an import more simple.

   .. code:: python

      # Don't allow importing this, and make recognizable that
      # the above imports are not to follow. Sometimes code imports
      # setup and then Nuitka ends up including itself.
      if __name__ != "__main__":
         sys.exit("Cannot import 'setup' module of Nuitka")

-  Scons: Don't scan for ``ccache`` on Windows, the ``WinLibs`` package
   contains it nowadays, and since it's now required to be used, there
   is no point for this code anymore.

-  Minor cleanups coming from trying out ``ruff`` as a linter on Nuitka,
   it found a few uses of not using ``not in``, but that was it.

Tests
=====

-  Removed test with chinese filenames, we need to avoid chinese names
   in the repo. These have been seen as preventing installation on some
   systems that are not capable of handling them in the git, zip, pip
   tooling, so lets avoid them entirely now that Nuitka handles these
   just fine.

-  Tests: More macOS standalone tests that need to be bundles were
   getting the project configuration to do it.

Summary
=======

This release added much needed tools for our Nuitka Package
configuration, but also cleans up scalability and optimization that was
supposed to work, but did not yet, or not anymore.

The usability improved again, as it does always, but the big
improvements for scalability that will implement existing algorithms
more efficient, are yet to come, this release was mainly driven by the
need to get ``torch`` to work in its latest version out of the box with
stable Nuitka, but this couldn't be done as a hotfix

********************
 Nuitka Release 2.0
********************

This release had focus on new features and new optimization. There is a
really large amount of compatibility with things newly added, but also
massive amounts of new features, and esp. for macOS and Windows, lot of
platform specified new abilities and corrections.

Bug Fixes
=========

-  Fix, workaround for private functions as Qt slots not having names
   mangled. Fixed in 1.9.1 already.

-  Fix, when using Nuitka with ``pdm`` it was not detected as using pip
   packages. Fixed in 1.9.1 already.

-  Fix, for ``pydantic`` our lazy loader parser didn't handle all cases
   properly yet. Fixed in 1.9.1 already.

-  Standalone: Added data files for ``pyocd`` package. Fixed in 1.9.1
   already.

-  Standalone: Added DLL for ``cmsis_pack_manager`` package. Fixed in
   1.9.1 already.

-  Standalone: Fix, the specs expanded at run time in some causes could
   contain random characters. Fixed in 1.9.2 already.

-  Fix, ``{"a":b, ...}.get("b")`` could crash at runtime. Fixed in 1.9.2
   already.

-  Standalone: Added data files for ``pyproj`` package. Fixed in 1.9.2
   already.

-  Standalone: Added more metadata requirements for ``transformers``
   package. Fixed in 1.9.2 already.

-  Plugins: Fix, could crash when including packages from the command
   line, if they had yaml configuration that requires checking the using
   module, e.g. anti-bloat work. Fixed in 1.9.3 already.

-  Standalone: Added support for ``delphifmx`` package. Fixed in 1.9.4
   already.

-  Android: Fix, cannot exclude ``libz`` on that platform, it's not a
   full Linux OS. Fixed in 1.9.3 already.

-  Standalone: Add needed DLLs for ``bitsandbytes`` package. Fixed in
   1.9.3 already.

-  Windows: Fix, newer ``joblib`` was not working anymore. Fixed in
   1.9.3 already.

-  Windows: Fix, could crash when working with junctions that switch
   drives. Fixed in 1.9.3 already.

-  Fix, was crashing with poetry installed environments. Fixed in 1.9.3
   already.

-  Standalone: Added support for newer ``chromadb`` package. Fixed in
   1.9.3 already.

-  Fix, could crash in report creation on modules excluded that were
   asked via command line for inclusion. Fixed in 1.9.3 already.

-  Anti-Bloat: Fix for newer ``streamlit``, it was causing
   ``SyntaxError`` for the compilation. Fixed in 1.9.4 already.

-  Arch: Added support for their OS release file location too. Fixed in
   1.9.4 already.

-  Windows: Fix, MinGW64 doesn't accept chinese module names a C source
   files. Use short paths for these instead. Fixed in 1.9.4 already.

-  Standalone: Added missing DLL for ``libusb_package`` package. Fixed
   in 1.9.4 already.

-  Fix, properly skip directories with non-module top level names when
   trying to find top level packages of distributions. Fixed in 1.9.4
   already.

-  Fix, avoid memory leak bug in triggered by ``rich`` package. Fixed in
   1.9.4 already.

-  Python3.11+: Fix, didn't detect non-keywords on star dict calls in
   some cases. Fixed in 1.9.4 already.

-  Fix, avoid crashes due to unrecognized installers on macOS and
   Windows, some packages that are built via legacy fallbacks of certain
   pip versions do not leave any indication of their origin at all.
   Fixed in 1.9.4 already.

-  Windows: Fix, need to indicate that the program is long path aware or
   else it cannot work with the paths. Fixed in 1.9.4 already.

-  Debian: The ``extern`` namespace might not exist in the
   ``pkg_resources`` module, make the code work with versions that
   remove it and use the proper external package names then. Fixed in
   1.9.6 already.

-  Compatibility: Fix, need to also have ``.exists`` method in our files
   reader objects. Fixed in 1.9.5 already.

-  macOS: Fix, PyQt5 standalone can fail due to ``libqpdf`` too.

-  Compatibility: Make ``dill-compat`` plugin support module mode too,
   previously this only worked for executables only. Fixed in 1.9.6
   already.

-  Standalone: Added data file for ``curl_cffi`` package. Fixed in 1.9.6
   already.

-  Windows: Fix warnings given by MinGW64 in debug mode for onefile
   compilation. Fixed in 1.9.6 already.

-  Python2: The handling of DLL permission changes was not robust
   against using unicode filenames. Fixed in 1.9.7 already.

-  Python2: Fix, could crash on Debian packages when detecting their
   installer. Fixed in 1.9.7 already.

-  Standalone: Added required data file for ``astor`` package. Fixed in
   1.9.7 already.

-  Reports: Fix, in case of build crashes during optimization, the bug
   report creation could be crashing because the module is not in the
   list of done modules yet. Fixed in 1.9.7 already.

-  Python2: Fix, ``unittest.mock`` was not yet available, code
   attempting to use it was crashing the compilation. Fixed in 1.9.7
   already.

-  Accelerated: Fix, tensorflow configuration removing ``site`` usage
   needs to apply only to standalone mode. Fixed in 1.9.7 already.

-  Plugins: Fix, the ``get_dist_name`` Nuitka Package Configuration
   function could crash in some rare configurations. Fixed in 1.9.7
   already.

-  Standalone: Added necessary data file for ``pygame`` package. Added
   in 1.9.7 already.

-  Standalone: Fix, was not properly handling standard library
   overloading module names for decisions. Inclusion and compilation
   mode were made as if the module was part of the standard library,
   rather than user code. This is now properly checking if it's also an
   actual standard library module.

-  Plugins: Fix, crashing on missing absence message with no UPX binary
   was found.

-  Windows: Fix, couldn't load extension modules from UNC paths, so
   standalone distributions failed to launch from network drives. This
   now works again and was a regression from adding support for symlinks
   on Windows.

-  Standalone: Added support for non-legacy ``pillow`` in ``imageio``
   package.

-  Standalone: Added required ``easyOCR`` data file.

-  Nuitka-Python: Fix, do not demote to non-LTO for "too many" modules
   there in the default auto mode, it doesn't work without it.

-  Fix, ``python setup.py install`` could fail. Apparently it tries to
   lookup Nuitka during installation, which then could fail, due to
   hacks we due to make sure wheels are platform dependent. That hack is
   of course not really needed for install, since no collision is going
   to happen there.

-  macOS: Fix, the standard ``matplotlib`` plugin that uses native UI
   was not included yet, and it was also not working due to bindings
   requiring uncompiled functions, which is now worked around.

-  Compatibility: Add back PySide6 workaround for overloading names like
   ``update`` with slots.

-  Standalone: Added ``geopandas`` data files.

-  Python2: Fix, code objects must be made from ``str`` exactly,
   ``unicode`` however was used in some configurations after recent
   improvements to the run time path handling.

-  Standalone: Added missing data files for ``boto``, the predecessor of
   ``boto3`` as well.

-  Standalone: Added missing DLL for ``tensorflow`` factorization
   module.

-  Compatibility: Fix, PySide2 and PySide6 signal disconnection without
   arguments were not working yet.

-  Standalone: Added support for ``toga``.

-  Scons: Fix, need to Avoid picking up ``clang`` from PATH on Windows
   with ``--clang`` provided, as only our WinLibs version is really
   working.

-  Fix, version of ``setuptools`` when included (which we try to avoid
   very much) was ``None`` which breaks some users of it, now it's the
   correct version so checks of e.g. ``setuptools_scm`` can succeed.

-  Fix, icon options for platforms were conflated, so what should be
   windows only icon could get used on other platforms as well.

-  Fix, could not create compiled methods from compiled methods. Also
   now errors out for invalid types given properly.

New Features
============

-  Plugins: Added support for module decisions, these are ``parameters``
   provided by the user which can be used to influence the Nuitka per
   package configuration with a new ``get_parameter`` function. We are
   using these to control important choices in the user, sometimes
   warning it to make that decision, if the default can be considered
   problematic.

-  Plugins: Added support for ``variables`` in Nuitka package
   configurations. We can now query at compile time, values from
   installed packages and use them, e.g. to know what backend is to be
   used.

-  Standalone: Added module decision to disable Torch JIT. This is
   generally the right idea, but the decision is still asked for since
   some packages and programs want to do Torch Tracing, and that is then
   disabled as well. This makes a bunch of transformers programs work.

-  Standalone: Added module decision to disable Numba JIT. This makes
   ``numba`` work in some cases, but not all. Some packages go very deep
   with JIT integration, but simpler uses will now compile.

-  New option ``--include-onefile-external-data`` allows you to specify
   file patterns that you included by other data files others, but to
   put those files not inside, but on the outside of the onefile binary.
   This makes it easier to create deployments fully within Nuitka
   project configuration, and to change your mind back and forth without
   adding/removing the data file option.

-  macOS: Added new value ``auto`` for detecting signing identity, if
   only one is available in the system.

-  macOS: Added support for ``--copyright`` and ``--trademark``
   information to be in app bundles as well, this was previously Windows
   only.

-  Windows: Added support for using junctions in the Python environment,
   these are used e.g. when installing via ``scoop``. Added in 1.9.2
   already.

-  Added option ``--cf-protection`` to select the control flow
   protection mode for the GCC compiler and deviate from default values
   of some environments to less strict values.

-  Reports: Added output filename to report, mainly intended for
   automatically locating the compilation result independent of options
   used.

-  Plugins: Now provides a checksum for yaml files, but not yet verifies
   them at runtime, to ask the user to run the checker tool to update it
   when they make modifications.

-  Windows: Detect when we create too large compiled executables. There
   is a limit of 2GB that you might e.g. violate by attempting to embed
   very large files. This doesn't cover onefile yet.

-  Watch: The tool can now create PRs with the changes in Nuitka-Watch
   for merging, this is for using it in the CI.

-  Watch: Scanning for Python versions now requires ``pipenv`` to be
   installed in them to be found.

-  Watch: Added ability to create branch and PR from watch run results.

-  Plugins: Added ``overridden-environment-variables`` feature to
   package configuration. These are environment variable changes that
   only last during the import of that module and are undone later.

-  Plugins: Added ``force-environment-variables`` feature to package
   configuration. These are environment variable changes done on module
   import that are not undone.

-  Nuitka-Action: Nuitka options that can be given multiple times,
   cannot be specified multiple times in your workflow. As a workaround,
   Nuitka now allows in Actions, to use new lines as separator. This is
   best done with this kind of quoting a multiline string.

   .. code:: yaml

      include-data-dir: |
         a=b
         c=d

-  The Nuitka Package Configuration ``no-auto-follow`` now applies
   recursively, i.e. that a top level package can have it, and not every
   sub-package that uses a package but should not be automatically
   followed, does have to say this. With this e.g. ``networkx``
   configuration became simpler, and yet covered automatically older
   versions as well, and future changes too.

-  Windows: Added support for compiling in case sensitive folders. When
   this option is enabled, using ``os.path.normcase`` can make filenames
   not found, so with a few cleanups, for lazy code that wasn't really
   using the APIs designed for comparisons and filename suffix testing,
   this works now better.

-  The ``__compiled__`` value has a new attribute ``containing_dir``
   that allows to find where a module, accelerate executable, a
   standalone dist folder, a macOS app bundle, or the onefile binary
   lives in a consistent fashion. This allows esp. better use than
   ``sys.argv[0]`` which points deep into the ``.app`` bundle, and can
   be used cross platform.

Optimization
============

-  Scalability: Avoid variables that are not shared to be treated as if
   they were, marking their type shape as ``tshape_unknown`` in the
   first micro pass. These micro passes are not visible, but basically
   constitute a full visit of the module tree over and over, until no
   more optimization is changing it. This can lead to quicker
   resolution, as that unknown type shape effectively disallowed all
   optimization for variables and reduce the number of necessary micro
   passes by one.

-  Escaped variables did provide a type shape ``tshape_unknown`` and
   while a lot of optimization looks for value knowledge, and gets by
   the escaped nature of the value, sometimes, this was seriously
   inhibiting some of the type based optimization.

-  Loop type shape analysis now succeeds in detecting the types for this
   code example, which is sort of a break-through for future performance
   enhancements in generated code.

   .. code:: python

      # Initial the value of "i" is "NUITKA_NINT_UNASSIGNED" in its
      # indicator part. The C compiler will remove that assignment
      # as it's only checked in the assignment coming up.
      i = 0
      # Assignment from a constant, produces a value where both the C
      # and the object value are value. This is indicated by a value
      # of "NUITKA_NINT_BOTH_VALID". The code generation will assign
      # both the object member from a prepared value, and the clong
      # member to 0.

      # For the conditional check, "NUITKA_NINT_CLONG_VALID" will
      # always be set, and therefore function will resort to comparing
      # that clong member against 9 simply, that will always be very
      # fast. Depending on how well the C compiler can tell if an overflow
      # can even occur, such that an object might get created, it can even
      # optimize that statically. In this case it probably could, but we
      # do not rely on that to be fast.
      while i < 9:  # RICH_COMPARE_LT_CBOOL_NINT_CLONG
         # Here, we might change the type of the object. In Python2,
         # this can change from ``int`` to ``long``, and our type
         # analysis tells us that. We can consider another thing,
         # not "NINT", but "NINTLONG" or so, to special case that
         # code. We ignore Python2 here, but multiple possible types
         # will be an issue, e.g. list or tuple, float or complex.
         # So this calls a function, that returns a value of type
         # "NINT" (actually it will become an in-place operation
         # but lets ignore that too).
         # That function is "BINARY_OPERATION_ADD_NINT_NINT_CLONG"(i, 1)
         # and it is going to check if the CLONG is valid, add the one,
         # and set to result to a new int. It will reset the
         # "NUITKA_NINT_OBJECT_VALID" flag, since the object will not be
         # bothered to create.
         i = i + 1

      # Since "NUITKA_INT_OBJECT_VALID" not given, need to create the
      # PyObject and return it.
      return i

-  Python3.11+: Use ``tomllib`` from standard library for our distutils
   integration into pyproject based builds.

-  Avoid late specialization for ``None`` returns in generators and do
   it during tree building already, to remove noise.

-  Added successful detection of static libpython for self compiled
   Python Linux and macOS. This makes it work with ``pyenv`` as well.

-  Standalone: Avoid including ``.pyx`` files when scanning for data
   files, these are code files too, in this case source files that are
   definitely unused most of the time.

-  macOS: Make static libpython default with CPython for more compact
   standalone distribution and faster binaries.

-  Remove non-existent entries from ``sys.path``, avoiding many file
   system lookups during import scans.

-  Anti-Bloat: Avoid using ``triton`` in ``torch`` package in more
   cases. Added in 1.9.2 already.

-  Anti-Bloat: Avoid using ``pytest`` in ``knetworkx`` package in more
   cases. Added in 1.9.2 already.

-  Anti-Bloat: Avoid using ``IPython`` in ``distributed`` package. Added
   in 1.9.3 already.

-  Anti-Bloat: Avoid using ``dask`` in ``skimage``. Added in 1.9.3
   already.

-  Anti-Bloat: Avoid using ``triton`` in the ``bitsandbytes`` package.
   Added in 1.9.3 already.

-  Anti-Bloat: Avoid ``IPython`` in ``tf_keras`` package as well. Added
   in 1.9.6 already.

-  Anti-Bloat: Avoid ``unittest`` in ``mock.mock`` module. Added in
   1.9.7 already.

-  Avoid importing ``setuptools_scm`` during compilation when using the
   ``tqdm`` inline copy, this also avoids a warning on Ubuntu. Added in
   1.9.7 already.

-  Anti-Bloat: Avoid ``doctest`` in ``skimage`` in their ``tifffile``
   inline copy as well. Added in 1.9.7 already.

-  Anti-Bloat: Avoid ``h5py.tests`` with older ``h5py`` as well. Added
   in 1.9.7 already.

-  Anti-Bloat: Using ``distributed.utils_test`` is also considered using
   ``pytest``.

-  Anti-Bloat: Avoid ``IPython`` in the ``pip`` package.

-  Anti-Bloat: Avoid ``site`` module for older ``tensorflow`` versions
   too.

-  Anti-Bloat: Avoid more ``unittest`` usages in ``tensorflow``
   packages.

-  Anti-Bloat: Avoid ``nose`` in ``skimage`` package.

-  Anti-Bloat: Avoid ``nose`` in ``networkx`` package.

-  Anti-Bloat: Avoid ``nose`` in ``pywt`` package.

Organizational
==============

-  UI: Change template paths over from ``%VAR%`` to ``{VAR}``.

   The old spec values are migrated transparently and continue to work,
   but get a warning when used.

   The new code detects unknown variable names and more formatting
   issues than before.

   Using only the ``{PID}`` value for process ID, is now making it
   temporary value for onefile, that was previously a bug.

   The main benefit and reason of doing this, is that Windows
   ``CMD.EXE`` does expand those values before Nuitka sees them as even
   with quoting ``%TEMP%`` is the current one on the building machine, a
   recipe for disaster. As some people still use that, and e.g.
   ``os.system`` or ``subprocess`` with ``shell=True`` will use it too,
   this is just not sustainable for a good user experience.

   As a result, compile time and run time variables now clash, there is
   e.g. ``{VERSION}`` (program version information given) and
   ``{Version}`` (Nuitka version), and we should clean that up too.

-  Project: Added Code of Conduct. Adapted from the one used in the
   Linux kernel.

-  UI: Warnings given by Nuitka used to be in red color, changed those
   to be yellow for consistency.

-  User Manual: Added pointer for Nuitka-Action `Nuitka-Action
   <https://github.com/Nuitka/Nuitka-Action>`__ for users interested in
   using Nuitka in GitHub workflows.

-  Added ``.gitignore`` to build folder that just causes these folders
   to be ignored by git.

-  User Manual: Added information on how to debug fork bombs from
   created binaries.

-  Debugging: The output of ``--experimental=--report-refcounts`` that
   we use to show leaks of compiled time objects at program exit, now
   counts and reports on functions, generator objects and compiled cells
   as well.

-  Quality: Warnings from ``yamllint`` not disabled are errors. These
   were only output, but didn't cause the autoformat to error exit yet.

-  UI: Enhanced formatting of info traces, drop the ``:INFO`` part that
   shouts, and reserve that for errors and warnings. Also format info
   messages to make sure they fit into the line.

-  UI: Changed ``--show-source-changes`` to accept module pattern to
   make it easier to only see the ones currently being worked on. To get
   the old behavior of showing everything, use ``*`` as a pattern.

-  UI: Allow using ``~`` in data files source path for command line
   options and expand it properly.

-  Quality: Enhanced schema for our package configuration yaml files to
   detect suffixes with leading dots, that is not wanted. These now fail
   checks, but we also tolerate them now.

-  Quality: Check module names used in the package configuration yaml
   files for validity, this catches e.g. trailing dots.

-  Quality: Make sure to really prefer ``clang-format`` from Visual Code
   and MSVC for formatting C code, otherwise a system installed one
   could be used that gives slightly different outputs.

-  Scons: Allow disabling to enforce no warnings for C compilation

   Currently only for gcc, where we need it until loop tracing is
   better, we can now use ``--experimental=allow-c-warnings`` options to
   make ``--debug`` work for some known currently unavoidable warnings.

-  macOS: Make ``--macos-create-app-bundle`` imply standalone mode, it's
   not working or useful for accelerated mode anyway.

-  Standalone: Added support for using self-compiled Python versions
   that are not installed on Linux and macOS. This avoids having to do
   ``make install`` and can ease debugging with changes made in Python
   core itself. Added in 1.9.6 already.

-  Release: Added ability to simple re-date hotfixes. Previously the
   version bump commit needed to be dropped, now a fixup commit is easy
   to generate.

-  Release: Man pages are no longer built during package builds, but are
   available statically in the git, which should make it easier.

-  Release: Disable verbose output in package installation of Nuitka, it
   never was any use, and just makes things hard to read.

-  UI: Check user yaml file present immediately. Otherwise it was
   crashing when parsing yaml files first time with less comprehensible
   exceptions. Added in 1.9.7 already.

-  Quality: Updated to latest ``rstfmt``, ``black`` and ``isort``
   versions.

-  Debian: Remove references to PDF documentation that no longer exists.

-  Quality: Do not crash when collecting modified files due to deleted
   files.

-  UI: Detect the Alpine flavor of Python as well.

-  UI: Detect ``manylinux`` Pythons as a Python flavors as well.

-  UI: Detect self compiled uninstalled Python as a dedicated flavor.

Cleanups
========

-  For the Nuitka-Action part of the available options is now generated
   from Nuitka option definitions itself, adding some previously missing
   options as a result. As a result, adding
   ``--include-onefile-external-data`` was automatic this time.

-  The warnings for onefile only options without onefile mode provided
   have been moved to common code, and in some cases were having wrong
   texts corrected.

-  Use enum definitions in the Nuitka Package Configuration schema
   rather than manual ``oneOf`` types.

-  The User Manual was proof read and had a bunch of wordings improved.

-  Cleanup, avoid "unused but set variable" warning from the C compiler
   for hard some forms of hard imports.

-  Prefer ``os.getenv`` over ``os.environ.get`` for readability.

-  Changed parts of the C codes that ``clang-format`` had a hard time
   with to something more normal.

Tests
=====

-  When locating the standalone binary created, use a compilation report
   and resolve the path specified there. This allows macOS app bundles
   to be used in these tests as well.

-  Made the PyQt tests executable on macOS too adding necessary options.

-  Added reference test case for unpacking into a list, this was not
   covered but under suspect of reference leaking which turns out to be
   wrong.

-  Much enhanced usage of ``virtualenv`` in the ``distutils`` test
   cases. We make more sure to delete them even in case of issues. We
   disable warnings during Nuitka package installation. The code to
   execute a case was factored out and became more clear. We now handle
   errors in execution with stating what case actually failed, this was
   a bit hard to tell previously. Also do not install Nuitka when a
   pyproject case is used, since the build tool installs Nuitka itself.

Summary
=======

This release deserves the 2.0 marker, as it is ground breaking in many
ways. The loop type analysis stands out on the optimization front. This
will open an avenue for much optimized code at least for some benchmark
examples this summer.

The new features for package configuration, demonstrate abilities to
avoid plugins for Nuitka, where those previously would have been used.
The new ``variables`` and ``parameters`` made it unnecessary to have
them, and still add compile time variable use and user decisions and
information, without them.

The scope of supported Python configurations got expanded a bit, and the
the usual slew of anti-bloat work and new packages supported, makes
Nuitka an ever more round package.

The improved user dialog with less noisy messages and slightly better
coloring, continues a trend, where Nuitka becomes more and more easy to
use.

.. include:: ../dynamic.inc
