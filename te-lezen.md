---
layout: books
title: To Read — Pepijn Vloemans
---

[← pepijn.xyz](/) · [Books I've read](/boeken.html)

# To Read

The pile of books I still want to read, organised by theme. Once read, they move to [Books](/boeken.html) with a mini review.

{% for group in site.data.to_read %}
## {{ group.theme }}

{% for book in group.books %}
**{{ book.title }}**{% if book.author %} by {{ book.author }}{% endif %}{% if book.note %}  
{{ book.note }}{% endif %}

{% endfor %}
{% endfor %}
