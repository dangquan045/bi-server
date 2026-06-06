#!/usr/bin/env python
# -*- coding: utf-8 -*-
__author__ = "Tomia"
__maintainer__ = "Tomia"
__email__ = "tomia@elsanow.io"
__version__ = "2.0.0"


import attr
import requests
from .records import Record


@attr.s
class CustomModules(Record):

    module_name = attr.ib(default="")

    def create_custome_record(self, data):
        return self.create_record(data=data)


