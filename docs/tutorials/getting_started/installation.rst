.. _installation:

Installation
============

This tutorial should help you get Energia up and running on your PC.

What you are going to need:

1. A computer
2. Internet access
3. Will power


Folder Structure
----------------

We can keep scripts, input data and results in separate folders.

.. code-block:: text

    ├── projects/
    │   ├── .venv/
    │   ├── lifecycle.py
    │   └── technoeconomic.ipynb
    ├── data/
    │   ├── weather.csv
    │   └── cost.xlsx
    └── results/
        └── base_case/
            ├── run.energia
            ├── emission.csv
            └── cost_breakdown.png

In this example, the Python script and Jupyter notebook share an
environment in ``projects/.venv``. We keep the inputs in ``data`` and
save the solution and plots for each case in a folder under ``results``.


Getting Python
---------------

Energia supports standard CPython 3.12 through 3.15 on Linux, Windows and
Apple silicon. On Intel Macs, use Python 3.12 or 3.13 because Numba has
no Intel Mac wheels for Python 3.14 or 3.15.

Python can be downloaded from the `official website <https://www.python.org/downloads/>`_.
It is also available through the Microsoft Store on Windows, Homebrew on Mac, and various Linux package managers.

The examples below use Python 3.13.


Setting up an Environment
-------------------------

Open a terminal in the folder that contains your scripts (``projects``
in our example). Python's `venv module <https://docs.python.org/3.13/library/venv.html>`_
creates the environment. We will use ``pip`` to install packages in it.

On Windows, use the Python launcher in Command Prompt or PowerShell.

.. code-block:: bat

    py -3.13 -m venv .venv

On macOS or Linux, use the Python interpreter directly.

.. code-block:: bash

    python3.13 -m venv .venv

.. tip::

    If you prefer conda, run ``conda create --name env python=3.13``
    followed by ``conda activate env``. Then skip to **Installing Energia**.


Activating an Environment
-------------------------

Each time you open a new terminal, activate the environment for your
project. Choose the command for your shell.

**Windows Command Prompt**

.. code-block:: bat

    .venv\Scripts\activate.bat

**Windows PowerShell**

.. code-block:: powershell

    .\.venv\Scripts\Activate.ps1

**Bash or Zsh on macOS and Linux**

.. code-block:: bash

    source .venv/bin/activate


Installing Energia
------------------

Install the published package ``energiapy``. To check which version Python
loads, import ``energia`` in the same environment.

.. code-block:: bash

    python -m pip install energiapy
    python -c "import energia; print(energia.__version__)"

The package includes the default HiGHS solver through Gana.

Energia 2.5.1 supports Gana 1.9 through 2.3 (``gana[highs]>=1.9.0,<2.4``).
The base installation includes Pint for physical units. For profiles with
named coordinates, install the optional xarray support.

.. code-block:: bash

    python -m pip install "energiapy[labeled]"

To upgrade from earlier releases, run the following command.

.. code-block:: bash

    python -m pip install --upgrade energiapy

If you already have an older compatible version of Gana, pip may keep it.
To use ``as_gana`` and interactive plots, upgrade both packages together.

.. code-block:: bash

    python -m pip install --upgrade energiapy "gana[highs]>=2.3,<2.4"

If you stay on Energia 2.3.0, pin ``gana==1.8.0`` to keep the previous
plotting API. See :ref:`new-features-updates` for the changes to plots
and grids.

Earlier development builds also used the version number 2.4.0. If you
installed one from Git, use a fresh environment for the PyPI release.

.. note::

    For the solar and wind models, install ``energiapy[all]``. On Python 3.15,
    pip may need to build ``h5py`` for ``pvlib``. Install the HDF5 development
    files first (``libhdf5-dev`` on Ubuntu), or use Python 3.14 for prebuilt
    wheels.

To run the notebooks locally, install and start JupyterLab in this environment.

.. code-block:: bash

    python -m pip install jupyterlab
    jupyter lab

.. tip::

    To use the development version, install Git and run the following
    command in a fresh environment. To reproduce a specific revision,
    replace ``main`` with its commit hash.

    .. code-block:: bash

        python -m pip install git+https://github.com/TAMUparametric/energiapy.git@main


.. _ides:

Integrated Development Environments (IDEs)
------------------------------------------

If you use an IDE, select the same Python environment there.

- **Visual Studio Code**: `Python environments in VS Code <https://code.visualstudio.com/docs/python/environments>`_

- **PyCharm**: `Configuring Python interpreter <https://www.jetbrains.com/help/pycharm/configuring-python-interpreter.html>`_

- **Google Colab**: :doc:`Try without installation <trying_energia>`
