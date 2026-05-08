from django import template

register = template.Library()


@register.filter
def split_pipe(value):
    """Split a pipe-delimited string into a list. Safe for empty strings."""
    if not value:
        return []
    return [s.strip() for s in value.split("|") if s.strip()]


@register.filter
def count_high_scorers(resumes, threshold=60):
    """Count resumes whose score is >= threshold."""
    try:
        return sum(1 for r in resumes if r.score >= float(threshold))
    except Exception:
        return 0
