.. title:: Decision-making with Energia

.. The home template places these five lessons beside the network diagram.
   Each excerpt and the download use the same runnable Python file.

.. |model| replace:: :download:`Full model (.py) <_static/frontpage/renewable_hydrogen.py>`

.. container:: ep-lesson

   .. container:: ep-text

      .. rubric:: Start with what flows.

      The solar farm and the wind farm supply the same resource, electricity.
      Name it ``power`` once and use it in all three processes. The electrolyzer
      also takes in water and releases hydrogen and oxygen.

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

      The solar farm produces 0.75 units of electricity per unit of sunlight.
      The wind farm produces 0.85 per unit of wind input. The electrolyzer
      needs 1 ÷ 0.019 units of electricity for each unit of hydrogen. Negative
      signs mark inputs. Oxygen leaves alongside hydrogen.

   .. container:: ep-code-block

      energia-py |model|

      .. literalinclude:: _static/frontpage/renewable_hydrogen.py
         :language: python
         :start-after: # %% Setup Processes
         :end-before: # %% Connect Sites

      The electrolyzer balance is written per unit of hydrogen.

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

      Here, all three plants share one site and one electricity balance.
      Each can sit idle.

.. container:: ep-lesson

   .. container:: ep-text

      .. rubric:: Deliver two units of hydrogen.

      Set a minimum delivery of 2 units of hydrogen. The site can draw at most
      22 units of water and 100 units each of sunlight and wind. The
      electrolyzer can release the oxygen it produces.

   .. container:: ep-code-block

      energia-py |model|

      .. literalinclude:: _static/frontpage/renewable_hydrogen.py
         :language: python
         :start-after: # %% Set Targets
         :end-before: # %% Optimize!

      All quantities and prices use the case study’s model units.

.. container:: ep-lesson

   .. container:: ep-text

      .. rubric:: Which farm runs first?

      At 567 per unit of electricity, solar costs less than wind at 990.
      The solar farm supplies its full 75 units. The wind farm covers the
      remaining 30.263. Water adds 0.001 per unit consumed.

      .. container:: ep-result

         Minimum cost
            **72,485.54**
         Solar generation
            75.000
         Wind generation
            30.263
         Water used
            18.453
         Hydrogen delivered
            2.000

         Quantities and cost are in model units.

   .. container:: ep-code-block

      energia-py |model|

      .. literalinclude:: _static/frontpage/renewable_hydrogen.py
         :language: python
         :start-after: # %% Optimize!

      Solved with Energia 2.3.0 and HiGHS. All quantities and prices use model units.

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
