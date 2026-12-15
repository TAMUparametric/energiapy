{% include 'autosummary/heading.rst' %}

.. automodule:: {{ fullname }}
{% for label, members in [
    (_('Module Attributes'), attributes),
    (_('Functions'), functions),
    (_('Classes'), classes),
    (_('Exceptions'), exceptions)
] if members %}
   .. rubric:: {{ label }}

   .. autosummary::
{% for item in members %}
      {{ item }}
   {%- endfor %}
{% endfor -%}
{% if modules %}
.. rubric:: Modules

.. autosummary::
   :toctree:
   :recursive:
{% for item in modules %}
   {{ item }}
{%- endfor %}
{% endif %}
