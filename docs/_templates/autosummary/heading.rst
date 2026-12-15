{% if fullname != 'energia' -%}
.. _{{ fullname }}:

{% endif -%}
{{ ('Energia' if fullname == 'energia' else fullname.rsplit('.', 1)[-1]) | escape | underline('-') }}
