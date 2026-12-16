.. title:: Decision-making with Energia

.. The home template places these five lessons beside the network diagram.
   Each excerpt and the download use the same runnable Python file.

.. |model| replace:: :download:`Full model (.py) <_static/frontpage/renewable_hydrogen.py>`

.. container:: ep-lesson

   .. container:: ep-text

      .. rubric:: Start with what flows.

      Both farms supply electricity to the electrolyzer. We measure electricity
      in megawatt-hours (MWh) and water, hydrogen and oxygen in tonnes (t).
      The whole model covers one site and one period.

   .. container:: ep-code-block

      energia-py |model|

      .. literalinclude:: _static/frontpage/renewable_hydrogen.py
         :language: python
         :start-after: # %% Define Flows
         :end-before: # %% Setup Processes

      Run the five steps in order in one Python session.

.. container:: ep-lesson

   .. container:: ep-text

      .. rubric:: How do the flows change?

      We measure the available solar electricity (``sun``) and wind electricity
      (``wind``) in MWh. Each MWh supplied by either farm adds 1 MWh to
      the shared electricity balance (``power``).

      Using the `rounded mass balance for electrolysis <https://www.gov.uk/guidance/hydrogen-production-by-electrolysis-of-water-emerging-techniques#water-supply-and-use>`_,
      **9 t of pure water yield 1 t of hydrogen and 8 t of oxygen**.
      We assume the electrolyzer needs 1 ÷ 0.019 MWh of electricity per
      tonne of hydrogen, about 52.63 MWh.

   .. container:: ep-code-block

      energia-py |model|

      .. literalinclude:: _static/frontpage/renewable_hydrogen.py
         :language: python
         :start-after: # %% Setup Processes
         :end-before: # %% Connect Sites

      Negative signs mark inputs. The electrolyzer balance is per tonne of hydrogen.

.. container:: ep-lesson

   .. container:: ep-text

      .. rubric:: An integrated modeling environment

      Model commodity flows across multiple spatial and temporal scales.
      Define the infrastructure that produces, stores and transports those
      commodities, the materials needed to build it, and the energy systems
      that power it.

   .. container:: ep-code-block

      energia-py |model|

      .. literalinclude:: _static/frontpage/renewable_hydrogen.py
         :language: python
         :start-after: # %% Connect Sites
         :end-before: # %% Set Targets

      All three plants share one site. We set each plant’s minimum
      operation to zero. How does the delivery target affect that choice?

.. container:: ep-lesson

   .. container:: ep-text

      .. rubric:: Deliver two tonnes of hydrogen.

      Deliver at least 2 t of hydrogen using at most 22 t of pure water.
      The solar farm can supply up to 75 MWh and the wind farm up to 85 MWh.
      The oxygen can leave the site.

   .. container:: ep-code-block

      energia-py |model|

      .. literalinclude:: _static/frontpage/renewable_hydrogen.py
         :language: python
         :start-after: # %% Set Targets
         :end-before: # %% Optimize!

      Producing 2 t requires about 105.263 MWh. Neither farm can supply
      that much alone, so both farms and the electrolyzer must operate.

.. container:: ep-lesson

   .. container:: ep-text

      .. rubric:: How much electricity should each farm supply?

      We use illustrative rates in currency units (CU). Solar costs
      567 CU/MWh, wind costs 990 CU/MWh and water costs 0.001 CU/t.
      The cheaper solar farm supplies its full 75 MWh. Wind covers the rest.

      .. container:: ep-result

         Minimum cost
            **72,485.54 CU**
         Solar generation
            75 MWh
         Wind generation
            30.263 MWh
         Water used
            18 t
         Hydrogen delivered
            2 t
         Oxygen released
            16 t

         18 t of water = 2 t of hydrogen + 16 t of oxygen.

   .. container:: ep-code-block

      energia-py |model|

      .. literalinclude:: _static/frontpage/renewable_hydrogen.py
         :language: python
         :start-after: # %% Optimize!

      Solved with Energia |release| and HiGHS.

.. toctree::
   :maxdepth: 6
   :hidden:
   :titlesonly:

   tutorials/index
   examples/case_studies/index
   publication_history
   changelog
   license
   api
