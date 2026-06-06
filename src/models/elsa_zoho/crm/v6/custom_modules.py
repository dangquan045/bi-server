#!/usr/bin/env python
# -*- coding: utf-8 -*-
__author__ = "Quan Nguyen"
__maintainer__ = "Quan Nguyen"
__email__ = "quan.nguyen@elsanow.io"
__version__ = "6.0.0"


import attr
from .records import Record


@attr.s
class CustomModules(Record):

    module_name = attr.ib(default="")

    def create_custome_record(self, data):
        return self.create_record(data=data)

    def search_custom_record(self, *args, **kwargs):
        return self.search_record(*args, **kwargs)

