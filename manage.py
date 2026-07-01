#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
import warnings

# Suppress DeprecationWarning from razorpay's internal use of pkg_resources.
# This is a razorpay library issue, not our code — can't be fixed without
# a new razorpay release.  Safe to suppress.
warnings.filterwarnings(
    'ignore',
    message='pkg_resources is deprecated',
    category=UserWarning,
)


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
