from django import template
import locale

register = template.Library()

@register.filter
def vnd_format(value):

    try:
        # Chuyen ve so nguyen
        value = int(value)
        # Format voi dau phay ngan cach hang nghin
        formatted = "{:,}".format(value).replace(",", ",")
        return f"{formatted} VND"
    except (ValueError, TypeError):
        return value