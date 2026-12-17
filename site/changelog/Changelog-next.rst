:orphan:

########################################
 Upcoming Release |NUITKA_VERSION_NEXT|
########################################

.. include:: ../changelog/changes-hub.inc

This document outlines the changes for the upcoming **Nuitka**
|NUITKA_VERSION_NEXT| release, serving as a draft changelog. It also
includes details on hot-fixes applied to the current stable release,
|NUITKA_VERSION|.

It currently covers changes up to version **4.5rc1**.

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

New Features
============

-  None yet.

Optimization
============

-  None yet.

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

Tests
=====

-  None yet.

Cleanups
========

-  **Windows:** The buffer size passed to ``swprintf`` during onefile
   temporary path expansion counted bytes instead of wide characters. It
   now counts wide characters as the API expects, with no behavior
   change since timestamp strings fit the buffer either way. (Fixed in
   4.4.2 already.)

Summary
=======

This release is currently under active development and is not yet
feature-complete.

.. include:: ../dynamic.inc
