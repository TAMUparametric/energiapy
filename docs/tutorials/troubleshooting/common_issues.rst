.. _common_issues:

Common Issues
=================


Name exclusivity
-----------------

Each component needs a unique name within a model. What happens
if we use ``solar`` for both a resource and a process?

.. code-block:: python

    from energia import Model, Resource, Process

    m = Model()

    m.solar = Resource()
    m.solar = Process()


.. code-block:: console

    Traceback (most recent call last):
      ...
    AttributeError: solar already defined


Give the two components distinct names, such as ``m.sun`` for the
resource and ``m.solar_farm`` for the process.


Wrong Python Version
--------------------

Energia 2.x requires Python 3.12 or later. With an older interpreter,
``pip`` may select an older compatible release or fail to find one.
The 2.x examples use a different API from the 1.x releases.

Check the Python version in your active environment.

.. code-block:: console

    $ python --version
    Python 3.13.5

Check the Energia version in your script or notebook.

.. code-block:: python

    import energia
    print(energia.__version__)

Compare the output with the version used to build this documentation.

.. parsed-literal::

    |release|

If the installed version differs, check which interpreter your notebook
or editor uses. See the :doc:`installation guide <../getting_started/installation>`
to create a new environment with a supported version of Python.
