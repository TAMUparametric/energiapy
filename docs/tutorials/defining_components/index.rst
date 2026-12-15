.. _defining-components:

Components
==========

.. container:: energia-page-lead

   Describe what the system contains, where it operates, and the periods
   in which its decisions apply.

Start with the :doc:`overview <overview>` to connect the component names
to the wind-and-factory example. Then choose a guide for the part of your
system you want to describe.

.. container:: energia-reference-list

   :doc:`Measurement <measurement>`
      Declare units and choose a consistent basis for the model's inputs.

   :doc:`Time <temporal>`
      Define periods and relate the temporal scales used in the model.

   :doc:`Locations and connections <spatial>`
      Describe sites and the links that form a spatial network.

   :doc:`Resources <resource>`
      Declare resources such as electricity, water, and hydrogen, and
      distinguish their roles in the system.

   :doc:`Processes <process>`
      Represent conversions from resource inputs to outputs.

.. toctree::
   :maxdepth: 1
   :caption: Components
   :hidden:

   overview
   measurement
   temporal
   spatial
   resource
   process

.. container:: energia-page-next

   Once the components are in place, use
   :doc:`Attributes <../handling_attributes/index>` to specify their
   quantities, limits, and input data.
