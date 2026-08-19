# -*- coding: utf-8 -*-
"""Compatibility helpers for extensions that still inspect removed package attrs."""
from importlib import metadata

import marshmallow
import marshmallow.utils


def ensure_marshmallow_compat():
    if not hasattr(marshmallow, '__version__'):
        marshmallow.__version__ = metadata.version('marshmallow')
    if not hasattr(marshmallow.utils, 'is_instance_or_subclass'):
        marshmallow.utils.is_instance_or_subclass = _is_instance_or_subclass


def _is_instance_or_subclass(value, cls):
    try:
        return issubclass(value, cls)
    except TypeError:
        return isinstance(value, cls)
