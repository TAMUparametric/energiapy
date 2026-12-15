.. title:: Tutorials

.. _tutorials:
.. _begin:

Build an energy system, one step at a time.
===========================================

.. container:: energia-tutorial-intro

   .. container:: energia-tutorial-copy

      Start with a wind farm supplying a factory. Then give the system
      more to do.

      Each lesson adds one physical idea to the same small model.
      Along the way, we learn how to describe the system, solve it,
      and understand its decisions.

      :doc:`Start with wind and a factory → <getting_started/first_optimization_model>`

   .. raw:: html

      <figure class="energia-starting-system">
      <svg aria-labelledby="system-title system-desc" role="img" viewBox="0 0 370 227">
      <title id="system-title">The starting energy system</title>
      <desc id="system-desc">A wind farm and purchases from the grid supply electricity to meet factory demand.</desc>
      <defs><marker id="arrow" markerHeight="6" markerWidth="6" orient="auto-start-reverse" refX="7" refY="4" viewBox="0 0 8 8"><path d="M0 0 8 4 0 8Z" fill="currentColor"></path></marker><marker id="wind-arrow" markerHeight="6" markerWidth="6" orient="auto" refX="7" refY="4" viewBox="0 0 8 8"><path class="wind-fill" d="M0 0 8 4 0 8Z"></path></marker></defs>
      <g class="system-lines" fill="none" stroke-width="1.3">
      <path class="wind-stroke" d="M116 83H178V116H205" marker-end="url(#wind-arrow)"></path>
      <path d="M116 169H178V136H205" marker-end="url(#arrow)"></path>
      <path d="M247 126H292" marker-end="url(#arrow)"></path>
      </g>
      <g class="wind-stroke" fill="none" stroke-linecap="round" stroke-width="1.5">
      <path d="M64 50v-23m0 23-20 10m20-10 20 10m-20-10v42M87 35V19m0 16-14 7m14-7 14 7m-14-7v38"></path>
      <circle class="paper-fill" cx="64" cy="50" r="2.7"></circle><circle class="paper-fill" cx="87" cy="35" r="2"></circle>
      </g>
      <text class="wind-label" text-anchor="middle" x="65" y="112">Wind farm</text>
      <text class="diagram-text" text-anchor="middle" x="65" y="174">Grid</text>
      <circle class="resource-node" cx="226" cy="126" r="21" stroke-width="1.3"></circle>
      <path class="power-symbol" d="m229 111-10 16h8l-4 14 12-19h-8Z"></path>
      <text class="diagram-text" text-anchor="middle" x="226" y="169">Electricity</text>
      <g class="factory-lines" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.4"><path d="M297 143v-30l14 9v-9l14 9v-20h10v41Z"></path><path d="M302 130h5v5h-5Zm11 0h5v5h-5Zm11 0h5v5h-5Z"></path></g>
      <text class="diagram-text" text-anchor="middle" x="316" y="169">Factory</text>
      </svg>
      <figcaption>One wind farm. One factory. Four hours.</figcaption>
      </figure>

.. _lessons:

One system, five lessons.
-------------------------

Keep what you have built. Add the next idea.

.. raw:: html

   <div class="energia-lesson-list">
   <details class="energia-lesson" id="wind" open="">
   <summary><span class="energia-lesson-number wind">01</span><span class="energia-lesson-summary"><span class="energia-lesson-title">Wind and a factory</span><span class="energia-lesson-question">When the wind varies, how much electricity must we buy?</span></span><span aria-hidden="true" class="energia-lesson-chevron">+</span></summary>
   <div class="energia-lesson-body"><p>Match a factory’s electricity demand with wind generation and grid purchases over four hours. Start by seeing why the timing of supply matters.</p><div class="energia-lesson-concepts"><span>Resources</span><span>Processes</span><span>Hourly balances</span></div><a href="getting_started/first_optimization_model.html">Open the first lesson <span aria-hidden="true">→</span></a></div>
   </details>
   <details class="energia-lesson" id="hydrogen">
   <summary><span class="energia-lesson-number hydrogen">02</span><span class="energia-lesson-summary"><span class="energia-lesson-title">Hydrogen production</span><span class="energia-lesson-question">What changes when electricity also makes hydrogen?</span></span><span aria-hidden="true" class="energia-lesson-chevron">+</span></summary>
   <div class="energia-lesson-body"><p>Add an electrolyzer and a hydrogen delivery requirement. Keep the factory’s demand, and account for electricity, water, hydrogen, and oxygen together.</p><div class="energia-lesson-concepts"><span>Conversion recipes</span><span>Linked resource balances</span></div><a href="getting_started/hydrogen_production.html">Make hydrogen at the site <span aria-hidden="true">→</span></a></div>
   </details>
   <details class="energia-lesson" id="solar">
   <summary><span class="energia-lesson-number solar">03</span><span class="energia-lesson-summary"><span class="energia-lesson-title">Solar and optionality</span><span class="energia-lesson-question">Which available sources should the system use, and when?</span></span><span aria-hidden="true" class="energia-lesson-chevron">+</span></summary>
   <div class="energia-lesson-body"><p>Give the site another way to make electricity. Let wind, solar, and grid purchases share the work, and see why an available asset does not have to operate.</p><div class="energia-lesson-concepts"><span>Alternative supply</span><span>Availability</span><span>Operating choices</span></div><a href="getting_started/solar_optionality.html">Choose the supply mix <span aria-hidden="true">→</span></a></div>
   </details>
   <details class="energia-lesson" id="storage">
   <summary><span class="energia-lesson-number storage">04</span><span class="energia-lesson-summary"><span class="energia-lesson-title">Storage</span><span class="energia-lesson-question">Can we make hydrogen now and deliver it later?</span></span><span aria-hidden="true" class="energia-lesson-chevron">+</span></summary>
   <div class="energia-lesson-body"><p>Add a hydrogen tank. Production and delivery can now happen in different hours, connected by the amount held in storage.</p><div class="energia-lesson-concepts"><span>Inventory</span><span>Chronology</span><span>Storage limits</span></div><a href="getting_started/hydrogen_storage.html">Keep hydrogen for later <span aria-hidden="true">→</span></a></div>
   </details>
   <details class="energia-lesson" id="transport">
   <summary><span class="energia-lesson-number transport">05</span><span class="energia-lesson-summary"><span class="energia-lesson-title">Transportation</span><span class="energia-lesson-question">How do we deliver that hydrogen to another location?</span></span><span aria-hidden="true" class="energia-lesson-chevron">+</span></summary>
   <div class="energia-lesson-body"><p>Move the delivery requirement to a customer at a second site. Connect the locations with a route and follow hydrogen from production through storage to its destination.</p><div class="energia-lesson-concepts"><span>Locations</span><span>Connections</span><span>Transport limits</span></div><a href="getting_started/hydrogen_transportation.html">Deliver hydrogen to another site <span aria-hidden="true">→</span></a></div>
   </details>
   </div>

.. _reference:

Return to an idea.
------------------

Use the modeling guides when you want to look more closely at a part
of your model.

.. container:: energia-guide-links

   :doc:`Model setup <getting_started/initializing_models>`
      Begin a model and inspect its structure.

   :doc:`Components <defining_components/index>`
      Describe what the system contains.

   :doc:`Attributes <handling_attributes/index>`
      Express what each component can do.

   :doc:`Formulation and solving <mathematical_program/index>`
      Follow the equations and choose a solver.

   :doc:`Plotting <plotting/index>`
      Read and share the results.

   :doc:`Weather data <additional_features/index>`
      Prepare renewable availability from observations.

.. container:: energia-tutorial-next

   Ready to explore a complete model?

   :doc:`Browse Built Models → <../examples/case_studies/applications>`

.. toctree::
   :maxdepth: 1
   :hidden:
   :titlesonly:
   :caption: Start here

   Installation <getting_started/installation>
   Try in your browser <getting_started/trying_energia>

.. toctree::
   :maxdepth: 1
   :hidden:
   :titlesonly:
   :caption: Build an energy system

   Wind and a factory <getting_started/first_optimization_model>
   Hydrogen production <getting_started/hydrogen_production>
   Solar and optionality <getting_started/solar_optionality>
   Storage <getting_started/hydrogen_storage>
   Transportation <getting_started/hydrogen_transportation>

.. toctree::
   :maxdepth: 1
   :hidden:
   :titlesonly:
   :caption: Modeling guide

   Model setup <getting_started/initializing_models>
   Components <defining_components/index>
   Attributes <handling_attributes/index>
   Formulation and solving <mathematical_program/index>
   Plotting <plotting/index>
   Weather data <additional_features/index>

.. toctree::
   :maxdepth: 1
   :hidden:
   :titlesonly:
   :caption: Help

   Common issues <troubleshooting/index>
