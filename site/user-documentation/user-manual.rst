:orphan:

.. meta::
   :description: User Manual of Nuitka with the details on how to use it
   :keywords: python,compiler,nuitka,manual

####################
 Nuitka User Manual
####################

This page is the recommended first read when you start using **Nuitka**.

This page will teach you more about **Nuitka** fundamentals and is the
recommended first read when you start using **Nuitka**.

.. contents:: Table of Contents
   :depth: 1
   :local:
   :class: page-toc

.. _nuitka-requirements:

**************
 Requirements
**************

To ensure smooth work of **Nuitka**, make sure to follow the system
requirements that include the following components:

.. contents::
   :depth: 1
   :local:

C Compiler
==========

You need a C compiler with support for **C11** or for older Python only,
a **C++** compiler for **C++03** [#]_.

**For Windows**, use one of the following compilers:

-  `Visual Studio 2022
   <https://www.visualstudio.com/en-us/downloads/download-visual-studio-vs.aspx>`_
   or higher. Use the default English language pack to enable **Nuitka**
   to filter away irrelevant outputs and, therefore, have the best
   results.

   Using ``--msvc=latest`` enforces using this compiler.

-  The **MinGW64** compiler (used with ``--mingw64``) option, must be
   the one Nuitka downloads, and it enforces that because there were
   frequent breakage with the complete tooling used. But note that
   MinGW64 does not work with Python 3.13 or higher, unless the
   experimental option ``--experimental=force-mingw64`` is used.

   ``--mingw64`` enforces using this compiler.

-  The **Zig** compiler (used with ``--zig``). On Windows, this is
   currently limited to compiling for **x64** (AMD64) Python. On other
   platforms, it can be used for all architectures it supports.

-  The **Clang-cl** compiler can be used if provided by the **Visual
   Studio** installer. Using ``--clang`` on Windows enforces the one
   from Visual Studio.

-  The **Clang** compiler can be used from the **MinGW64** download.

   Using ``--mingw64 --clang`` enforces using this **Clang**.

**For Linux**, use either the **GCC** from the system or an installed
**Clang**, or **Zig**.

**For macOS**, use the system **Clang** compiler. Install XCode via
Apple Store to be covered.

**For FreeBSD** on most architectures, use **Clang** or **GCC**, ideally
matching the system compiler.

**For Android** install the required packages using ``pkg install
patchelf ccache binutils ldd termux-elf-cleaner``.

**For other platforms**, use the **GCC** compiler of at least version
5.1 or higher. Use back-ports such as EPEL or SCL.

.. [#]

   Support for this **C11** is given with **GCC 5.1** or higher and all
   **Clang** versions

   The older **MSVC** compilers don't do it yet. But as a workaround, with
   Python 3.10 or older, the **C++03** language standard is significantly
   enough overlapping with **C11**, such that it is then used instead.

Python
======

|SUPPORTED_PYTHONS| are supported. If a stable Python release isn't
listed here, don't worry; it's being worked on and added as soon as
possible.

Experimental support for **Python 3.16** is also available, but it is
only partially supported at this time.

.. admonition:: Special cases need 2 Python installations

   In some scenarios, you might need to download an additional Python
   version. To get to know more, read the following statements:

-  If you use **Python 3.4**, additionally install either **Python 2**
   or **Python 3.5+**. You will need it during the compile time because
   **SCons** (which orchestrates the C compilation) does not support
   **Python 3.4**, but **Nuitka** does for some commercial users
   targeting Windows XP.

-  If you use the **Windows** opening system, don't use **Python 2**
   because **clcache** doesn't work with it. Install **Python 3.5+**
   instead. **Nuitka** finds these needed Python versions (for example,
   on **Windows** via registry); you shouldn't notice that as long as
   they are installed.

-  Other functionality is only available when another **Python**
   installs a specific package. For example, **Python2.x** can only
   achieve onefile compression if another **Python3** with the
   **zstandard** package is available.

.. admonition:: Important considerations

   -  **Moving binaries to other machines:** The created binaries can be
      made executable independent of the Python installation, with
      ``--mode=standalone``, ``--mode=onefile``, or ``--mode=app``
      options, but not with accelerated mode (the default).

   -  **Binary filename suffix:** The created binaries have an ``.exe``
      suffix on Windows. On other platforms, they have either no suffix
      in standalone mode or the ``.bin`` suffix, which you can remove or
      change with the ``--output-filename`` option. **Nuitka** adds the
      suffix for onefile and accelerated mode to make sure that the
      original script name and the binary name cannot ever collide, so
      we can safely overwrite the binary without destroying the source
      file.

   -  **Module mode filenames:** Python Extension modules cannot be
      renamed without breaking them, the filename and the module name
      have to match, so you must change the source filename to get the
      desired result.

   -  **It has to be a standard Python implementation:** You need a form
      of standard Python implementation, called **CPython**, to execute
      **Nuitka** because it's closely tied to the implementation details
      of it. Ideally, you use the `official Python
      <https://python.org>`__ only.

   -  **Homebrew (for macOS) is supported, but not ideal:** The
      resulting binaries are not as portable and specifically not
      backward portable.

   -  **Anaconda Python is supported:** The Anaconda distribution is
      making special adaptations for some ``conda`` packages that lead
      to errors and might have to be reported as issues, such that
      special treatment may be needed, but we add them as soon as they
      are reported.

   -  **Python from Microsoft Store**: Don't download Python from
      **Microsoft Store**, as it doesn't work properly.

   -  **Pyenv on macOS:** It is known that **macOS** **pyenv** does not
      work. Use **Homebrew** instead for self-compiled Python
      installations.

Operating System
================

**Nuitka** supports the following operating systems: **Android**,
**Linux**, **FreeBSD**, **NetBSD**, **OpenBSD**, **macOS**, and
**Windows** (32 bits/64 bits/ARM).

The portability of the generated code is excellent. Therefore, other
operating systems will work as well.

However, specific adjustments might be necessary, such as modifying
Nuitka's internal **SCons** usage or providing additional flags. Ensure
that the Python version matches the architecture of the C compiler, or
else you will get cryptic error messages.

Architecture
============

Supported Architectures are **x86**, **x86_64** (**AMD64**), and
**ARM**.

**Nuitka** generally does not use any hardware specifics and produces
portable C code. Therefore, many other architectures work out of the box
as well.

Generally, the architectures that **Debian** or **RHEL** support can be
considered good and tested, too; for example, **RISC-V** won't pose any
issues.

**************
 Installation
**************

For most systems, there will be packages on the :doc:`/doc/download` of
**Nuitka**. You can also install it from the source code via the
standard ``python setup.py install`` routine or even run it directly
from the source without installation.

.. note::

   All of **Nuitka's** dependencies are optional. The PyPI package
   installs the ones we cannot include as inline copies, but for example
   ``zstandard`` can be detected as installed in a different Python
   installation with no issues.

Notice for integration with **GitHub Workflows**, there is this
`Nuitka-Action <https://github.com/Nuitka/Nuitka-Action>`__ that you
should use that makes it easy to integrate. You ought to start with a
local compilation to iron out issues, but for deployment to multiple
platforms, **Nuitka-Action** will make that very easy with **Nuitka**.

Read also about the :ref:`Nuitka License <nuitka-standard-license>`.

********************
 Command Line Usage
********************

To use **Nuitka** via the command line, select one of the following ways
to ensure smooth execution.

Recommended way
===============

To execute **Nuitka** in the recommended way, enter the following
command:

.. code:: bash

   <the_right_python> -m nuitka

.. admonition:: Note

   Replace ``<the_right_python>`` with the specific Python interpreter
   executable you want to use. For example, ``python3.9 -m nuitka``.

By executing this command, you can know with certainty which Python
interpreter you are using with Nuitka and your uncompiled program.

Direct way
==========

Alternatively, you can run **Nuitka** directly from a source checkout
(or archive) without altering environment variables. You can execute
**Nuitka** seamlessly without having to manipulate the ``PYTHONPATH``
variable.

Simply execute the ``nuitka`` script directly without changing the
environment. You could add the ``bin`` directory to your ``PATH`` for
convenience, but that is optional; just use a qualified path to execute
it.

Moreover, if you want to execute with the right interpreter, run the
following command.

.. code:: bash

   <the_right_python> bin/nuitka

.. admonition:: Note

   If you encounter the **SyntaxError** message, you most certainly have
   picked the wrong interpreter for the program you are compiling.

Nuitka has a ``--help`` option to display its available functionalities.
To view it, run the following command:

.. code:: bash

   python -m nuitka --help

**************
 Python Flags
**************

The ``--python-flag=flag`` option changes specific Python behaviors
during compilation or runtime. Use the values from the table below. By
default Nuitka uses in some cases the flags it was invoked with, and
Python's standard behaviors apply unless modified by these flags.

+-------------------------+--------+------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Flag Name               | Short  | Description                                                                                                                                                |
+=========================+========+============================================================================================================================================================+
| ``isolated``            |        | Isolates the execution from the user's environment by ignoring variables like ``PYTHONPATH`` and not adding the user's site-packages directory to          |
|                         |        | ``sys.path``. By default, Python considers these external configurations.                                                                                  |
+-------------------------+--------+------------------------------------------------------------------------------------------------------------------------------------------------------------+
| ``main``                | ``-m`` | Compiles the input as a Python package. Nuitka uses ``package/__main__.py`` as the entry point, mimicking ``python -m package`` execution, instead of      |
|                         |        | compiling a single script file directly.                                                                                                                   |
+-------------------------+--------+------------------------------------------------------------------------------------------------------------------------------------------------------------+
| ``no_asserts``          | ``-O`` | Disables ``assert`` statements (they are not compiled or executed) and sets the built-in ``__debug__`` constant to ``False``. By default, ``assert``       |
|                         |        | statements are checked and ``__debug__`` is ``True``.                                                                                                      |
+-------------------------+--------+------------------------------------------------------------------------------------------------------------------------------------------------------------+
| ``no_docstrings``       |        | Discards doc strings during compilation, meaning ``__doc__`` attributes will be ``None``. This reduces compiled code size compared to the default behavior |
|                         |        | where doc strings are retained.                                                                                                                            |
+-------------------------+--------+------------------------------------------------------------------------------------------------------------------------------------------------------------+
| ``no_site``             | ``-S`` | Prevents the automatic import of the ``site`` module during interpreter startup. By default, ``site`` is imported, adding site-specific paths to           |
|                         |        | ``sys.path`` and running site customization, but otherwise it's just bloat and Nuitka is good at preserving that. Default for standalone mode.             |
+-------------------------+--------+------------------------------------------------------------------------------------------------------------------------------------------------------------+
| ``no_warnings``         |        | Suppresses runtime warnings issued through Python's ``warnings`` module. By default, such warnings might be printed to ``stderr``.                         |
+-------------------------+--------+------------------------------------------------------------------------------------------------------------------------------------------------------------+
| ``safe_path``           | ``-P`` | Prevents the *current working directory* from being automatically added to the start of module search during compilation and execution. This modifies      |
|                         |        | Python's default path setup, which might otherwise add the script's directory or the current directory depending on context. (See note below this table if |
|                         |        | used elsewhere).                                                                                                                                           |
+-------------------------+--------+------------------------------------------------------------------------------------------------------------------------------------------------------------+
| ``static_hashes``       |        | Disables the hash randomization used by default at runtime. With this flag, hashes are not random and behavior is more deterministic, however predictable. |
+-------------------------+--------+------------------------------------------------------------------------------------------------------------------------------------------------------------+
| ``unbuffered``          | ``-u`` | Forces the ``stdout`` and ``stderr`` streams to be unbuffered. Output is written immediately, bypassing the default line-buffering (for terminals) or      |
|                         |        | block-buffering (for files/pipes).                                                                                                                         |
+-------------------------+--------+------------------------------------------------------------------------------------------------------------------------------------------------------------+
| ``dont_write_bytecode`` | ``-B`` | Prevents Python from writing ``.pyc`` bytecode cache files to disk when importing modules during execution. By default, Python attempts to create ``.pyc`` |
|                         |        | files. **Note:** This is mainly for debugging Python's import mechanism itself and typically not relevant for Nuitka, as compiled modules do not use       |
|                         |        | ``.pyc`` files.                                                                                                                                            |
+-------------------------+--------+------------------------------------------------------------------------------------------------------------------------------------------------------------+

.. note::

   **Note on** ``safe_path`` / ``-P``: Standard Python's ``-P`` flag
   behavior is context-dependent, preventing the addition of either the
   *script's directory* or the *current working directory*. Nuitka
   prevents the *current directory* addition only.

.. _nuitka-project-options:

************************
 Nuitka Project Options
************************

One clean way to provide options to Nuitka, which you can always use for
your program, is to put them into the main file you compile. There is
even support for conditional options and options using pre-defined
variables. Check out this example:

.. code:: python

   # Compilation mode, support OS-specific options
   # nuitka-project-if: {OS} in ("Windows", "Linux", "Darwin", "FreeBSD"):
   #    nuitka-project: --mode=onefile
   # nuitka-project-else:
   #    nuitka-project: --mode=standalone

   # Set variables dynamically and use them later, e.g., for Windows metadata
   # nuitka-project-if: {OS} == "Windows":
   #    nuitka-project-set: MY_VERSION = __import__("mypkg").__version__
   #    nuitka-project: --file-version={MY_VERSION}

   # The PySide6 plugin covers qt-plugins
   # nuitka-project: --enable-plugin=pyside6
   # nuitka-project: --include-qt-plugins=qml

The comments must be at the start of lines, and the indentation inside
them marks an end of blocks, much like in Python. The supported
directives are ``nuitka-project:``, ``nuitka-project-if:``,
``nuitka-project-else:``, and ``nuitka-project-set:``.

Only ``nuitka-project-if:`` conditions and the expression part of
``nuitka-project-set: KEY = expression`` are evaluated as Python. Plain
``nuitka-project:`` lines are not Python expressions; they only use
``{variable}`` expansion.

For example, if you want to access the version information of a package,
you can use ``__import__("module_name").__version__`` in a
``nuitka-project-set`` directive. Custom variables defined that way can
then be reused in later project directives.

Before evaluating Python expressions or expanding option values, Nuitka
expands ``{variable}`` for your custom variables and a pre-defined set
of system variables:

Table with supported variables:

+-----------------------+--------------------------------+------------------------------------------+
| Variable              | What this Expands to           | Example                                  |
+=======================+================================+==========================================+
| {MAIN_DIRECTORY}      | Directory of the compiled file | some_dir/maybe_relative                  |
+-----------------------+--------------------------------+------------------------------------------+
| {OS}                  | Name of the OS used            | Linux, Windows, Darwin, FreeBSD, OpenBSD |
+-----------------------+--------------------------------+------------------------------------------+
| {Version}             | Version of Nuitka              | e.g. (1, 6, 0)                           |
+-----------------------+--------------------------------+------------------------------------------+
| {Commercial}          | Version of Nuitka Commercial   | e.g. (2, 1, 0)                           |
+-----------------------+--------------------------------+------------------------------------------+
| {Arch}                | Architecture used              | x86_64, arm64, etc.                      |
+-----------------------+--------------------------------+------------------------------------------+
| {GIL}                 | Python with or without GIL     | boolean                                  |
+-----------------------+--------------------------------+------------------------------------------+
| {Flavor}              | Variant of Python              | e.g. Debian Python, Anaconda Python      |
+-----------------------+--------------------------------+------------------------------------------+
| {PYTHON_VERSION}      | Python version (major.minor)   | e.g. 3.10                                |
+-----------------------+--------------------------------+------------------------------------------+
| {PYTHON_VERSION_FULL} | Full Python version            | e.g. 3.10.11                             |
+-----------------------+--------------------------------+------------------------------------------+

The use of ``{MAIN_DIRECTORY}`` is recommended when you want to specify
a filename relative to the main script, for example, for use in the data
file options or to locate user package configuration files near the main
script,

.. code:: python

   # nuitka-project: --include-data-files={MAIN_DIRECTORY}/my_icon.png=my_icon.png
   # nuitka-project: --user-package-configuration-file={MAIN_DIRECTORY}/user.nuitka-package.config.yml

.. _data-files:

************
 Data Files
************

Data files are all the files of your Python program except for code.
These files might be images, configuration files, or text documents.
**Nuitka** offers several options to handle these data files during the
compilation.

.. _code-is-not-data-files:

Code is not Data Files
======================

.. important::

   Code is not Data Files

   Nuitka does not consider code to be data files and will not include
   DLLs or Python files as data files. Because code files without proper
   treatment will not work on other systems unless you know what you are
   doing.

In the following table, we list code file types.

+------------+----------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------------+---------------------------------------------------------------------------------------+-----+-----------------------------------------------------------------------------------------------------+
| Suffix     | Rationale                                                                              | Solution                                                                                               |                                                                                       |     |                                                                                                     |
+============+========================================================================================+========================================================================================================+=======================================================================================+=====+=====================================================================================================+
| ``.py``    | Nuitka trims even the stdlib modules to be included. If it doesn't see Python code, so |                                                                                                        | Use ``--include-module`` on them instead                                              |     |                                                                                                     |
|            | dependencies are not analyzed, and it will not work.                                   |                                                                                                        |                                                                                       |     |                                                                                                     |
+------------+----------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------------+---------------------------------------------------------------------------------------+-----+-----------------------------------------------------------------------------------------------------+
| ``.pyc``   | Same as ``.py``.                                                                       | Use ``--include-module`` on their source code instead.                                                 |                                                                                       |     |                                                                                                     |
+------------+----------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------------+---------------------------------------------------------------------------------------+-----+-----------------------------------------------------------------------------------------------------+
| ``.pyo``   | Same as ``.pyc``.                                                                      | Use ``--include-module`` on their source code instead.                                                 |                                                                                       |     |                                                                                                     |
+------------+----------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------------+---------------------------------------------------------------------------------------+-----+-----------------------------------------------------------------------------------------------------+
| ``.pyw``   | Same as ``.py``.                                                                       | For including multiple programs, use multiple ``--main`` arguments instead.                            |                                                                                       |     |                                                                                                     |
+------------+----------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------------+---------------------------------------------------------------------------------------+-----+-----------------------------------------------------------------------------------------------------+
|            | ``.pyi``                                                                               | ``lazy``                                                                                               | Ignored because they are code-like and usually unnecessary at run time. For the       |     | Raise an issue if 3rd-party software needs it.                                                      |
|            |                                                                                        |                                                                                                        |                                                                                       |     |                                                                                                     |
|            |                                                                                        | that removes the need.                                                                                 | package that actually would depend on them, we made a compile time solution           |     |                                                                                                     |
+------------+----------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------------+---------------------------------------------------------------------------------------+-----+-----------------------------------------------------------------------------------------------------+
| ``.pyx``   | Ignored, because they are source code not used at run time                             |                                                                                                        |                                                                                       |     |                                                                                                     |
+------------+----------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------------+---------------------------------------------------------------------------------------+-----+-----------------------------------------------------------------------------------------------------+
|            | ``.dll``                                                                               | package configuration for it.                                                                          | These are ignored, since they **usually** are not data files. For the cases where 3rd |     | Create Nuitka Package Configuration for those, with ``dll`` section for the package that uses them. |
|            |                                                                                        |                                                                                                        | party packages use them as data, for example, ``.NET`` packages, we solve that in do. |     | For rare cases, a ``data-files`` section with special configuration might be the correct thing to   |
+------------+----------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------------+---------------------------------------------------------------------------------------+-----+-----------------------------------------------------------------------------------------------------+
| ``.dylib`` | Ignored since they are macOS extension modules or DLLs.                                | Need to add configuration with ``dll`` section or ``depends`` that are missing                         |                                                                                       |     |                                                                                                     |
+------------+----------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------------+---------------------------------------------------------------------------------------+-----+-----------------------------------------------------------------------------------------------------+
| ``.so``    | Ignored since they are Linux/BSD extension modules or DLLs.                            | Need to add configuration with ``dll`` section or ``depends`` that are missing                         |                                                                                       |     |                                                                                                     |
+------------+----------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------------+---------------------------------------------------------------------------------------+-----+-----------------------------------------------------------------------------------------------------+
| ``.exe``   | They are binaries on Windows.                                                          | You can add Nuitka Package Configuration to include those as DLLs and mark them as ``executable: yes`` |                                                                                       |     |                                                                                                     |
+------------+----------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------------+---------------------------------------------------------------------------------------+-----+-----------------------------------------------------------------------------------------------------+
| ``.bin``   | Same as ``.exe`` on Windows.                                                           |                                                                                                        |                                                                                       |     |                                                                                                     |
+------------+----------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------------+---------------------------------------------------------------------------------------+-----+-----------------------------------------------------------------------------------------------------+

Package data ``--include-package-data=PACKAGE``
===============================================

Include data files for the given package name. **Nuitka** omits data
files of packages by default but relies on package configuration to do
it. If that is not the case, use this option with the package name. If
you find you need to do it for a third-party package, feel free to let
us know through an :ref:`issue report <github-issue-tracker>` as we
strive to make most packages work out of the box.

DLLs and Python extension modules are not data files and are, by
default, never included by this option. See
:ref:`code-is-not-data-files` for more information about why.

You can use patterns for the filenames as indicated. After a ``:``
optionally, a filename pattern may be specified as well, selecting only
matching files.

Examples:
   -  ``--include-package-data=package_name`` (all files)
   -  ``--include-package-data=package_name:*.txt`` (only certain type)
   -  ``--include-package-data=package_name:some_filename.dat``
      (concrete file)

Data files by file patterns ``--include-data-files``
====================================================

Include data files by filenames in the distribution. Generally do not
use this for package data; see above for that there is
``--include-package-data`` that is easier to use and more likely
correct.

There are several allowed forms.

   -  ``--include-data-files=/path/to/file/some.txt=folder_name/some.txt``
      will copy a single file.

   -  ``--include-data-files=/path/to/file/*.txt=folder_name/some.txt``
      will copy a single file and complain if it's multiple sources, the
      use of a pattern is entirely for convenience here.

   -  ``--include-data-files=/path/to/files/*.txt=folder_name/`` will
      put all matching files into that folder.

   -  For a recursive copy, there is a form with three separated values
      ``--include-data-files=/path/to/scan=folder_name=**/*.txt`` that
      will preserve the directory structure and only copy files
      matching.

.. note::

   You can also use variables here if you use Nuitka project options,
   the most useful being ``{MAIN_DIRECTORY}`` that will allow you refer
   to where the compiled program lives and use relative paths to that.

Data files by directories ``--include-data-dir=DIRECTORY``
==========================================================

Include data files from a complete directory in the distribution. This
is recursive, meaning it includes files from subdirectories as well.

-  Use patterns with ``--include-data-files`` if you want non-recursive
   inclusion.

-  With ``--include-data-dir=/path/some_dir=data/some_dir`` you can
   include a data directory as a whole in the distribution.

-  Use the ``--noinclude-data-files`` to remove matching files, but you
   want to exclude them. In this fashion, those options reverse
   ``--include-data-files`` and other options.

Copy data files near the onefile ``--include-onefile-external-data=PATTERN``
============================================================================

Include the specified data file patterns outside of the onefile binary
rather than on the inside. Of course, using it only makes sense in the
case of ``--onefile`` compilation. First, files have to be specified as
included somehow. Then ``--include-onefile-external-data`` refers to
target paths, and rather than copying to the distribution, the path
refers to alongside the onefile executable produced.

.. _tweaks:

*******************************
 Nuitka Update Available Check
*******************************

By default, **Nuitka** checks for newer releases of itself and warns
when it is outdated. The ``--update-check`` option controls this, with
``never`` to disable the checking, ``force`` to force checking now,
``error`` to make outdated versions abort, ``warning`` (default) to
warn, or ``info`` to merely inform. This can also be set via the
environment variable ``NUITKA_UPDATE_CHECK``.

********
 Tweaks
********

This section includes customization options to enhance the appearance
and functionality of compiled binaries.

Icons
=====

The icon tweak allows you to customize the visual appearance of the
resulting executable file. This icon is what users will see when they
look at the file in their file explorer and in the taskbar or dock.

On **Windows**, you can provide a **PNG** file, an icon file, or a
template executable. These create binaries with icons on **Windows** and
may even be combined:

.. code:: bash

   python -m nuitka --onefile --windows-icon-from-ico=your-icon.png program.py
   python -m nuitka --onefile --windows-icon-from-ico=your-icon.ico program.py
   python -m nuitka --onefile --windows-icon-template-exe=your-icon.ico program.py

These create application bundles with icons on **macOS**:

.. code:: bash

   python -m nuitka --macos-create-app-bundle --macos-app-icon=your-icon.png program.py
   python -m nuitka --macos-create-app-bundle --macos-app-icon=your-icon.icns program.py

.. note::

   With **Nuitka**, you don't have to create platform-specific icons
   manually. Instead, it seamlessly converts various formats, such as
   **PNG** and others on the go during the build process.

App Mode
========

With ``--mode=app`` or the macOS specific option
``--macos-create-app-bundle``, an application bundle is created on
**macOS**, complete with icons and version information. Since 4.2,
``--mode=app`` also works on **Linux**, where it creates a ``.desktop``
file for the compiled result, usable with standalone and onefile, making
it easy for desktop environments to find and launch your application.

For the **macOS** bundle, ``--macos-app-macos-min-version`` sets the
minimum macOS version the app requires, and
``--macos-app-category-type`` sets the app category for the app store.

For the **Linux** app mode, ``--linux-app-icon`` selects the icon for
the desktop file, ``--linux-app-license`` the SPDX license expression of
the application, and ``--linux-app-console-mode`` controls whether a
terminal is opened on launch. The application ID is derived from
``--company-name`` and ``--product-name``.

Installer
=========

Since 4.2, **Nuitka** can create installers for the compiled standalone
or onefile result.

On **Windows**, an NSIS based installer is created with the
``--windows-create-installer`` option. It defaults to a setup executable
named after the program with a ``-setup.exe`` suffix, and has further
options for the install directory, shortcuts, a license file, and the
installation scope, see ``--help`` output for the details.

On **macOS**, the DMG creation, previously part of the app bundle
options, is now done as an installer with ``--macos-create-installer``,
replacing the former ``--macos-app-create-dmg`` option.

On **Linux**, an AppImage installer is created with the
``--linux-create-installer`` option, using ``appimagetool`` from
``PATH`` or a cached download, and ``--linux-installer-output`` changes
the output filename.

.. code:: bash

   python -m nuitka --mode=standalone --windows-create-installer program.py
   python -m nuitka --mode=standalone --macos-create-installer program.py
   python -m nuitka --mode=standalone --linux-create-installer program.py

**MacOS** Entitlements
======================

Entitlements define the capabilities and permissions that the
application has when running, such as access to audio, camera, or
calendar. Add entitlements for a **macOS** application bundle with the
option ``--macos-app-protected-resource`` (**macOS** only).

For example, if you want to request access to a microphone, use the
following option value
``--macos-app-protected-resource="NSMicrophoneUsageDescription:Microphone
access"`` giving both the Apple identifier and a human-readable one.

See the complete list in the `Protected resources
<https://developer.apple.com/documentation/bundleresources/information_property_list/protected_resources>`__
page.

.. note::

   If you have spaces in the entitlement description, quote the argument
   value. That prevents your shell from interpreting the spaces as two
   separate arguments for **Nuitka** causing.

**Windows** UAC Configuration
=============================

Request **Windows User Account Control** (**UAC**), to grant admin
rights on execution with ``--windows-uac-admin`` (**Windows** only). By
default, **Nuitka** compiles programs to run without special privileges.

Request **Windows User Account Control** (**UAC**), to enforce prompting
on the remote desktop with ``--windows-uac-uiaccess`` (**Windows**
only). See `Microsoft Documentation
<https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/user-account-control-allow-uiaccess-applications-to-prompt-for-elevation-without-using-the-secure-desktop>`__
on the topic for details about this.

**Windows** Console Window Control
==================================

On **Windows**, compiled programs open a console window by default. This
behavior is useful for displaying output and debugging, but it's not
always desirable. You can control this behavior with the
``--windows-console-mode`` option, which accepts the following values:

+---------+----------------------------------------------------------------------+
| Mode    | Description                                                          |
+=========+======================================================================+
| force   | (Default) Forces a console window to open. If the program is         |
|         | launched from an existing console, that console will be re-used.     |
+---------+----------------------------------------------------------------------+
| disable | Prevents a console window from opening. Use this for GUI programs    |
|         | that do not require console interaction.                             |
+---------+----------------------------------------------------------------------+
| attach  | Attaches to an existing console if the program is launched from one; |
|         | otherwise, no console window is created.                             |
+---------+----------------------------------------------------------------------+
| hide    | Forces a console window to be created, but immediately minimizes it. |
|         | The console window will typically flash briefly.                     |
+---------+----------------------------------------------------------------------+

Nuitka's default behavior mirrors that of ``python.exe``, while
``--windows-console-mode=disable`` corresponds to using ``pythonw.exe``.

.. note::

   Even with ``disable`` or ``attach`` some programs might still briefly
   open a console window due to the way Windows handles program
   execution. This is a **Windows** limitation and cannot be entirely
   avoided other than not launching those programs.

Splash screen
=============

Splash screens are helpful when program startup is slow. The startup of
**Nuitka** in **Onefile** is fast, but your program might need more
time. Moreover, you can't be sure how fast the computer used will be, so
it might be a good idea to have splash screens. Luckily, with
**Nuitka**, they are easy to add for **Windows**.

For the splash screen, you need to specify it as a **PNG** file. Make
sure to turn off the splash screen when your program is ready, meaning
it has completed the imports, prepared the window, or connected to the
database. To combine the code with the creation, compile the following
project syntax:

.. code:: python

   # nuitka-project: --onefile
   # nuitka-project: --onefile-windows-splash-screen-image={MAIN_DIRECTORY}/Splash-Screen.png

   # Whatever this is, obviously
   print("Delaying startup by 10s...")
   import time, tempfile, os
   time.sleep(10)

   # Use this code to signal the splash screen removal.
   if "NUITKA_ONEFILE_PARENT" in os.environ:
      splash_filename = os.path.join(
         tempfile.gettempdir(),
         "onefile_%d_splash_feedback.tmp" % int(os.environ["NUITKA_ONEFILE_PARENT"]),
      )

      if os.path.exists(splash_filename):
         os.unlink(splash_filename)

   print("Done... splash should be gone.")
   ...

   # Rest of your program goes here.

Onefile Child Grace Time
========================

When stopping a onefile application, the child process is given a grace
time to shut down before being hard killed. By default, Nuitka enforces
a timeout. You can disable this timeout and allow for an infinite grace
time (e.g. for debugging or special handlers) by using:

.. code:: bash

   --onefile-child-grace-time=infinity

The onefile bootstrap forwards manually sent ``SIGINT``, ``SIGQUIT``,
and ``SIGTERM`` to the child process. Signals originating from the
terminal, e.g. Ctrl-C, reach both parent and child already and are not
forwarded again, avoiding duplicate delivery. On non-Windows, the child
is also terminated when the parent exits.

Reports
=======

For analysis of your program and **Nuitka** packaging, the
:ref:`Compilation Report <compilation-report>` is available. You can
also make custom reports by providing your template or using one
built-in to **Nuitka**. These reports carry all the detailed
information; for example, when a module is imported but not found, you
can see where that happens.

.. note::

   We highly recommend that you provide the Compilation Report when
   reporting issues. With its detailed information, this report is a
   reliable tool for troubleshooting. It allows you to share precise
   insights into your program's compilation, aiding in swiftly resolving
   any issues that may arise.

Version Information
===================

You can attach copyright and trademark information, company name,
product name, and other elements to your compilation. You will see it in
the version information for the created binary on **Windows**, the
application bundle on **macOS**, and in the desktop file and AppStream
metadata of **Linux** app mode.

.. note::

   For some version information options, you can put any text you choose
   here, but make sure to quote the new lines appropriately for the
   shell to see this is one argument.

Product Name
------------

With the ``--product-name`` option, you specify the product's name to
use in version information. Defaults to the base filename of the created
binary; for example, when compiling ``MySoftware.py``, it becomes
``MySoftware``, but you can override it as you choose.

Company Name
------------

With the ``--company-name`` option, you specify the company name to use
in version information. On **Linux** app mode, it is used together with
the product name to derive the application ID, and is required for that.

Product Version
---------------

For **Windows**, there is a distinction between file and product
version, and **Nuitka** will, where applicable, also combine the two
into a single one if you specify both.

Use ``--product-version`` and ``--file-version`` to provide full version
information. It must be up to 4 numbers; for example, ``1.0.0.0`` and
``1.0`` will also be accepted. For **Windows** version information,
**Nuitka** adds zeros automatically. Non-numbers are not allowed here.

On **Linux** app mode, the product or file version is used as the
release version in the AppStream metadata.

File Description
----------------

You can also describe the created binary for use in the version
information with the option ``--file-description``. On **Windows**,
because it's mandatory in version information, **Nuitka** defaults it to
the binary filename, so for example, ``MySoftware.py`` becomes
``MySoftware.exe``, but it's better for you to provide one. On **Linux**
app mode, it is used as the summary of the AppStream metadata.

Copyright
---------

You can specify legal copyright information to display in the version
information with the ``--copyright`` option.

Trademarks
----------

You can specify legal trademark information to display in the version
information with the ``--trademark`` option.

.. _compilation-report:

********************
 Compilation Report
********************

When you use ``--report=compilation-report.xml`` Nuitka will create an
XML file with detailed information about the compilation and packaging
process. The report is growing in completeness with every release and
exposes module usage attempts, timings of the compilation, plugin
influences, data file paths, DLLs, and reasons why things are included
and why not.

Also, another form is available, where the report is free form and
according to a Jinja2 template of yours, and one that is included in
Nuitka. The same information as used to produce the XML file is
accessible.

For the template, the data is a dictionary with the same information as
used for the XML report. The authoritative list is the
``_getReportInputData`` function in ``nuitka/reports/Reports.py`` of the
Nuitka repository. These are its entries:

+------------------------------------+------------------------------------------------------------------------------------+
| Entry                              | Content                                                                            |
+====================================+====================================================================================+
| ``module_names``                   | Full names of all compiled modules                                                 |
+------------------------------------+------------------------------------------------------------------------------------+
| ``module_kinds``                   | Module full name to its node kind name                                             |
+------------------------------------+------------------------------------------------------------------------------------+
| ``module_sources``                 | Module full name to its source reference                                           |
+------------------------------------+------------------------------------------------------------------------------------+
| ``module_inclusion_infos``         | Module full name to inclusion information                                          |
+------------------------------------+------------------------------------------------------------------------------------+
| ``module_plugin_influences``       | Module full name to plugin influences                                              |
+------------------------------------+------------------------------------------------------------------------------------+
| ``module_timing_infos``            | Module full name to optimization timing information                                |
+------------------------------------+------------------------------------------------------------------------------------+
| ``module_generation_timing_infos`` | Module full name to code generation timing information                             |
+------------------------------------+------------------------------------------------------------------------------------+
| ``module_usages``                  | Module full name to used modules                                                   |
+------------------------------------+------------------------------------------------------------------------------------+
| ``module_distributions``           | Module full name to used distributions                                             |
+------------------------------------+------------------------------------------------------------------------------------+
| ``distribution_modules``           | Distribution name to modules from it                                               |
+------------------------------------+------------------------------------------------------------------------------------+
| ``module_distribution_usages``     | Module full name to distributions of used modules                                  |
+------------------------------------+------------------------------------------------------------------------------------+
| ``module_distribution_names``      | Module full name to used distribution names                                        |
+------------------------------------+------------------------------------------------------------------------------------+
| ``all_distributions``              | All used distributions, sorted                                                     |
+------------------------------------+------------------------------------------------------------------------------------+
| ``module_distribution_installers`` | Distribution name to its installer name                                            |
+------------------------------------+------------------------------------------------------------------------------------+
| ``module_distribution_vendored``   | Distribution name to whether it is vendored                                        |
+------------------------------------+------------------------------------------------------------------------------------+
| ``module_exclusions``              | Module full name to excluded module and reason                                     |
+------------------------------------+------------------------------------------------------------------------------------+
| ``included_metadata``              | Distribution name to included metadata reasons                                     |
+------------------------------------+------------------------------------------------------------------------------------+
| ``memory_infos``                   | Memory usage information                                                           |
+------------------------------------+------------------------------------------------------------------------------------+
| ``python_exe``                     | Python executable used                                                             |
+------------------------------------+------------------------------------------------------------------------------------+
| ``python_flavor``                  | Python flavor name                                                                 |
+------------------------------------+------------------------------------------------------------------------------------+
| ``python_version``                 | Full Python version                                                                |
+------------------------------------+------------------------------------------------------------------------------------+
| ``os_name``                        | Operating system name                                                              |
+------------------------------------+------------------------------------------------------------------------------------+
| ``arch_name``                      | Architecture name                                                                  |
+------------------------------------+------------------------------------------------------------------------------------+
| ``gil``                            | Whether the used Python has the GIL                                                |
+------------------------------------+------------------------------------------------------------------------------------+
| ``filesystem_encoding``            | Filesystem encoding                                                                |
+------------------------------------+------------------------------------------------------------------------------------+
| ``os_release``                     | Operating system release string                                                    |
+------------------------------------+------------------------------------------------------------------------------------+
| ``nuitka_version``                 | Nuitka version                                                                     |
+------------------------------------+------------------------------------------------------------------------------------+
| ``nuitka_commercial_version``      | Nuitka Commercial version or "not installed"                                       |
+------------------------------------+------------------------------------------------------------------------------------+
| ``nuitka_aborted``                 | Whether the compilation was aborted                                                |
+------------------------------------+------------------------------------------------------------------------------------+
| ``nuitka_exception``               | Exception that aborted the compilation, if any                                     |
+------------------------------------+------------------------------------------------------------------------------------+
| ``user_data``                      | User data from ``--report-user-provided``                                          |
+------------------------------------+------------------------------------------------------------------------------------+
| ``data_composer``                  | Data composer report values                                                        |
+------------------------------------+------------------------------------------------------------------------------------+
| ``output_run_filename``            | Result filename that is to be run                                                  |
+------------------------------------+------------------------------------------------------------------------------------+
| ``backend_executable``             | Backend executable filename                                                        |
+------------------------------------+------------------------------------------------------------------------------------+
| ``backend_executable_size``        | Backend executable size in bytes                                                   |
+------------------------------------+------------------------------------------------------------------------------------+
| ``onefile_executable``             | Onefile executable filename, if onefile mode                                       |
+------------------------------------+------------------------------------------------------------------------------------+
| ``onefile_executable_size``        | Onefile executable size in bytes                                                   |
+------------------------------------+------------------------------------------------------------------------------------+
| ``onefile_resource_mode``          | Resource mode used for the onefile binary                                          |
+------------------------------------+------------------------------------------------------------------------------------+
| ``onefile_reproducible``           | Whether the onefile binary is reproducible                                         |
+------------------------------------+------------------------------------------------------------------------------------+
| ``onefile_source_dir``             | Onefile source directory path, if onefile mode                                     |
+------------------------------------+------------------------------------------------------------------------------------+
| ``scons_error_report_data``        | Scons error report data                                                            |
+------------------------------------+------------------------------------------------------------------------------------+
| ``scons_resource_usage_data``      | Scons resource usage data                                                          |
+------------------------------------+------------------------------------------------------------------------------------+
| ``scons_ccache_stats``             | ccache statistics per module                                                       |
+------------------------------------+------------------------------------------------------------------------------------+
| ``installer_executable``           | Installer filename, if one was created                                             |
+------------------------------------+------------------------------------------------------------------------------------+
| ``installer_backend``              | Installer backend name                                                             |
+------------------------------------+------------------------------------------------------------------------------------+
| ``installer_tool_version``         | Installer tool version                                                             |
+------------------------------------+------------------------------------------------------------------------------------+
| ``c_compiler``                     | C compiler used                                                                    |
+------------------------------------+------------------------------------------------------------------------------------+
| ``cpp_flags``                      | Pre-processor flags                                                                |
+------------------------------------+------------------------------------------------------------------------------------+
| ``c_flags``                        | C flags                                                                            |
+------------------------------------+------------------------------------------------------------------------------------+
| ``cc_flags``                       | C compiler flags                                                                   |
+------------------------------------+------------------------------------------------------------------------------------+
| ``cxx_flags``                      | C++ compiler flags                                                                 |
+------------------------------------+------------------------------------------------------------------------------------+
| ``ld_flags``                       | Linker flags                                                                       |
+------------------------------------+------------------------------------------------------------------------------------+
| ``the_cc_name``                    | C compiler name                                                                    |
+------------------------------------+------------------------------------------------------------------------------------+
| ``the_compiler``                   | C compiler binary                                                                  |
+------------------------------------+------------------------------------------------------------------------------------+
| ``backend_resource_mode``          | Resource mode used for the backend binary                                          |
+------------------------------------+------------------------------------------------------------------------------------+
| ``backend_reproducible``           | Whether the backend binary is reproducible                                         |
+------------------------------------+------------------------------------------------------------------------------------+
| ``module_object_sizes``            | Object sizes per module                                                            |
+------------------------------------+------------------------------------------------------------------------------------+
| ``compilation_mode``               | Compilation mode used                                                              |
+------------------------------------+------------------------------------------------------------------------------------+
| ``performance_totals``             | Timing totals for optimization passes, code generation, C compilation, and linking |
+------------------------------------+------------------------------------------------------------------------------------+
| ``linker_cpu``                     | Linker CPU usage information from Scons resource usage                             |
+------------------------------------+------------------------------------------------------------------------------------+

On top of these, the template has the following helper functions
available:

+------------------------------+----------------------------------------+
| Function                     | Purpose                                |
+==============================+========================================+
| ``get_distribution_license`` | Get the license text of a distribution |
+------------------------------+----------------------------------------+
| ``get_distribution_name``    | Get the name of a distribution         |
+------------------------------+----------------------------------------+
| ``get_distribution_version`` | Get the version of a distribution      |
+------------------------------+----------------------------------------+
| ``quoted``                   | Quote a list of strings                |
+------------------------------+----------------------------------------+
| ``len``                      | Check the length of lists              |
+------------------------------+----------------------------------------+

If you have a template, you can use it like this
``--report-template=your_template.rst.j2:your_report.rst``. Using a
restructured text filename is only an example. You can use Markdown,
your own XML, or whatever you see fit. **Nuitka** will expand the
template with the compilation report data.

Currently, the following reports are available in **Nuitka** itself. You
use their name rather than a filename, and Nuitka will pick that one
instead.

+---------------+--------+--------------------------------------------------------+
| Report Name   | Status | Purpose                                                |
+===============+========+========================================================+
| LicenseReport | stable | Distributions used in a compilation with license texts |
+---------------+--------+--------------------------------------------------------+

.. note::

   The community can and should contribute more report types and help
   enhancing the existing ones for good looks.

***************************
 Unsupported functionality
***************************

The ``co_code`` attribute of code objects
=========================================

The code objects are empty for compiled functions. There is no bytecode
with Nuitka's compiled function objects, so there is no way to provide
it.

PDB
===

There is no tracing of compiled functions to which to attach a debugger.

.. include:: ../variables.inc
