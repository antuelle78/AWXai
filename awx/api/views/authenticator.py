# Copyright (c) 2024 Ansible, Inc.
# All Rights Reserved.

from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from awx.api.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
    SubListCreateAPIView,
    ListAPIView,
)
from awx.api import serializers
from awx.main.models import Authenticator, AuthenticatorMap
from awx.main.models.authenticator import get_all_authenticator_plugins


class AuthenticatorList(ListCreateAPIView):
    """List all authenticators or create a new authenticator."""

    model = Authenticator
    serializer_class = serializers.AuthenticatorSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Authenticator.objects.all().order_by("order", "name")


class AuthenticatorDetail(RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete an authenticator."""

    model = Authenticator
    serializer_class = serializers.AuthenticatorSerializer
    permission_classes = (IsAuthenticated,)


class AuthenticatorMapList(SubListCreateAPIView):
    """List all authenticator maps for an authenticator or create a new one."""

    model = AuthenticatorMap
    serializer_class = serializers.AuthenticatorMapSerializer
    parent_model = Authenticator
    relationship = "authenticator_maps"
    parent_key = "authenticator"
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        authenticator = self.get_parent_object()
        return AuthenticatorMap.objects.filter(authenticator=authenticator).order_by(
            "order", "name"
        )


class AuthenticatorMapDetail(RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete an authenticator map."""

    model = AuthenticatorMap
    serializer_class = serializers.AuthenticatorMapSerializer
    permission_classes = (IsAuthenticated,)


class AuthenticatorMapListAll(ListCreateAPIView):
    """List all authenticator maps or create a new one."""

    model = AuthenticatorMap
    serializer_class = serializers.AuthenticatorMapSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return AuthenticatorMap.objects.all().order_by("authenticator", "order", "name")


class AuthenticatorPluginsList(ListAPIView):
    """List all available authenticator plugins."""

    serializer_class = serializers.AuthenticatorPluginSerializer
    permission_classes = (IsAuthenticated,)
    pagination_class = None  # No pagination for plugins list

    def get_queryset(self):
        return []  # Not using queryset

    def list(self, request, *args, **kwargs):
        """Return list of available authenticator plugins"""
        plugins = get_all_authenticator_plugins()

        authenticators = []
        for plugin in plugins:
            authenticators.append(
                {
                    "type": plugin.type,
                    "configuration_schema": plugin.configuration_schema,
                    "documentation_url": getattr(plugin, "documentation_url", None),
                }
            )

        return Response({"authenticators": authenticators})
