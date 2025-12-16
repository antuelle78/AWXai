# Copyright (c) 2024 Ansible, Inc.
# All Rights Reserved.

from django.urls import re_path

from awx.api.views.authenticator import (
    AuthenticatorList,
    AuthenticatorDetail,
    AuthenticatorMapList,
    AuthenticatorMapDetail,
    AuthenticatorMapListAll,
    AuthenticatorPluginsList,
)

urls = [
    re_path(r"^$", AuthenticatorList.as_view(), name="authenticator_list"),
    re_path(
        r"^(?P<pk>[0-9]+)/$", AuthenticatorDetail.as_view(), name="authenticator_detail"
    ),
    re_path(
        r"^(?P<pk>[0-9]+)/authenticator_maps/$",
        AuthenticatorMapList.as_view(),
        name="authenticator_map_list",
    ),
]

authenticator_map_urls = [
    re_path(
        r"^$", AuthenticatorMapListAll.as_view(), name="authenticator_map_list_all"
    ),
    re_path(
        r"^(?P<pk>[0-9]+)/$",
        AuthenticatorMapDetail.as_view(),
        name="authenticator_map_detail",
    ),
]

authenticator_plugin_urls = [
    re_path(
        r"^$", AuthenticatorPluginsList.as_view(), name="authenticator_plugins_list"
    ),
]
