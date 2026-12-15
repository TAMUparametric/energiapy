.. _handling-attributes:

Attributes
==========

.. container:: energia-page-lead

   Specify the quantities that describe a component and the data that
   constrain them.

Begin with the list of attributes to find the quantity you need. The
remaining guides explain how inputs and model quantities are constructed
and connected.

.. container:: energia-reference-list

   :doc:`List of attributes <list_of_attrs>`
      Find names for capacity, operation, inventory, resource flows,
      and costs.

   :doc:`Attribute suffixes <attr_suffixes>`
      Apply bounds, nominal values, and normalization through attribute names.

   :doc:`Recipe cookbook <cookbook>`
      Inspect the recipes that construct an aspect when it is first used.

   :doc:`Instruction manual <manual>`
      Follow the instructions that handle declared input parameters.

   :doc:`Default components <default_components>`
      Find the components a model can create through its default attributes.

   :doc:`Dimensional mapping <dimensional_mapping>`
      Follow component families and their mappings into model dimensions.

.. toctree::
   :maxdepth: 1
   :caption: Attributes
   :hidden:

   list_of_attrs
   attr_suffixes
   cookbook
   manual
   default_components
   dimensional_mapping

.. container:: energia-page-next

   To see these declarations become an optimization problem, continue to
   :doc:`Formulation and solving <../mathematical_program/index>`.
