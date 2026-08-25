"""
STEP 11 bug fix: django-ratelimit's Ratelimited exception was falling
through to DRF's default handler and coming back as a misleading 403
"You do not have permission to perform this action." — wrong status code
(429 is correct for rate limiting) and a message that tells the student
the opposite of what actually happened. This wraps DRF's default handler
to special-case it into a proper, honest 429 response.
"""
from rest_framework.views import exception_handler as drf_default_exception_handler
from rest_framework.response import Response
from rest_framework import status
from django_ratelimit.exceptions import Ratelimited


def custom_exception_handler(exc, context):
    if isinstance(exc, Ratelimited):
        return Response(
            {'detail': 'Too many attendance requests. Please wait a moment and try again.'},
            status=status.HTTP_429_TOO_MANY_REQUESTS,
        )
    return drf_default_exception_handler(exc, context)