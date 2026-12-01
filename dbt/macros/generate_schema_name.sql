{#
  Puts models in datasets named <target dataset>_<folder>, e.g. dbt_dev_staging,
  dbt_dev_marts. This is dbt's default behaviour, written out so it is visible.
#}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- set default_schema = target.schema -%}
    {%- if custom_schema_name is none -%}
        {{ default_schema }}
    {%- else -%}
        {{ default_schema }}_{{ custom_schema_name | trim }}
    {%- endif -%}
{%- endmacro %}
