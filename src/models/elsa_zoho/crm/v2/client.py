#!/usr/bin/env python
# -*- coding: utf-8 -*-
__author__ = "Tomia"
__maintainer__ = "Tomia"
__email__ = "tomia@elsanow.io"
__version__ = "2.0.0"


import attr
from .leads import Leads
from .contacts import Contacts
from .deals import Deals
from .coql import COQL
from .user import Users
from .custom_modules import CustomModules


@attr.s
class CRMClient:
    crm_token = attr.ib()
    custom_module = attr.ib(default="")

    # TODO: crm_token validate

    def __attrs_post_init__(self):
        self.LEADS = Leads(self.crm_token)
        self.CONTACTS = Contacts(self.crm_token)
        self.DEALS = Deals(self.crm_token)
        self.COQL = COQL(self.crm_token)
        self.USERS = Users(self.crm_token)
        self.CUSTOM = CustomModules(self.crm_token, self.custom_module)
