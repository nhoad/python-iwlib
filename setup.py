# Project metadata lives in pyproject.toml. This file only exists because
# cffi's setuptools integration is configured through the cffi_modules
# keyword, which pyproject.toml has no equivalent for.
from setuptools import setup

setup(cffi_modules=["iwlib/_iwlib_build.py:ffibuilder"])
