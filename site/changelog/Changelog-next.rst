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

Tests
=====

-  None yet.

Cleanups
========

-  None yet.

Summary
=======

This release is currently under active development and is not yet
feature-complete.

.. include:: ../dynamic.inc
