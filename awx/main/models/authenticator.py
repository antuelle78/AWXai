# Copyright (c) 2024 Ansible, Inc.
# All Rights Reserved.

import re
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError

from awx.main.models.base import CommonModel, CommonModelNameNotUnique
from awx.main.fields import JSONBlob


__all__ = [
    "Authenticator",
    "AuthenticatorMap",
]


# Available authenticator plugin types
AUTHENTICATOR_PLUGIN_TYPES = [
    ("ansible_base.authentication.authenticator_plugins.ldap", "LDAP"),
    ("ansible_base.authentication.authenticator_plugins.azuread", "Azure AD"),
    ("ansible_base.authentication.authenticator_plugins.github", "GitHub"),
    (
        "ansible_base.authentication.authenticator_plugins.github_org",
        "GitHub Organization",
    ),
    ("ansible_base.authentication.authenticator_plugins.github_team", "GitHub Team"),
    (
        "ansible_base.authentication.authenticator_plugins.github_enterprise",
        "GitHub Enterprise",
    ),
    (
        "ansible_base.authentication.authenticator_plugins.github_enterprise_org",
        "GitHub Enterprise Organization",
    ),
    (
        "ansible_base.authentication.authenticator_plugins.github_enterprise_team",
        "GitHub Enterprise Team",
    ),
    (
        "ansible_base.authentication.authenticator_plugins.google_oauth2",
        "Google OAuth2",
    ),
    ("ansible_base.authentication.authenticator_plugins.keycloak", "Keycloak"),
    ("ansible_base.authentication.authenticator_plugins.oidc", "Generic OIDC"),
    ("ansible_base.authentication.authenticator_plugins.saml", "SAML"),
    ("ansible_base.authentication.authenticator_plugins.tacacs", "TACACS+"),
    ("ansible_base.authentication.authenticator_plugins.radius", "RADIUS"),
    ("ansible_base.authentication.authenticator_plugins.local", "Local"),
]

AUTHENTICATOR_MAP_TYPE_CHOICES = [
    ("allow", _("Allow")),
    ("is_superuser", _("Superuser")),
    ("role", _("Role")),
    ("organization", _("Organization")),
    ("team", _("Team")),
]


class Authenticator(CommonModel):
    """
    Model for authentication providers (LDAP, SAML, OAuth, etc.)
    """

    class Meta:
        app_label = "main"
        ordering = ["order", "name"]

    type = models.CharField(
        max_length=256,
        choices=AUTHENTICATOR_PLUGIN_TYPES,
        help_text=_("The type of authentication plugin."),
    )
    enabled = models.BooleanField(
        default=True,
        help_text=_("Enable or disable this authenticator."),
    )
    create_objects = models.BooleanField(
        default=True,
        help_text=_(
            "When enabled, users and teams will be automatically created when they authenticate."
        ),
    )
    remove_users = models.BooleanField(
        default=False,
        help_text=_(
            "When enabled, users will be removed when they are no longer present in the authentication source."
        ),
    )
    configuration = JSONBlob(
        default=dict,
        blank=True,
        help_text=_("Configuration settings for this authenticator (JSON format)."),
    )
    order = models.PositiveIntegerField(
        default=1,
        help_text=_(
            "The order in which this authenticator will be tried. Lower numbers are tried first."
        ),
    )
    slug = models.SlugField(
        max_length=256,
        unique=True,
        blank=True,
        help_text=_("A unique slug identifier for this authenticator."),
    )
    auto_migrate_users_to = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        default=None,
        on_delete=models.SET_NULL,
        related_name="auto_migrate_users_from",
        help_text=_("Automatically migrate users from this authenticator to another."),
    )

    def clean(self):
        super().clean()
        # Validate configuration based on authenticator type
        if self.type and self.configuration:
            plugin = get_authenticator_plugin(self.type)
            if plugin:
                errors = plugin.validate_configuration(self.configuration)
                if errors:
                    raise ValidationError({"configuration": errors})

    def save(self, *args, **kwargs):
        # Auto-generate slug if not provided
        if not self.slug:
            base_slug = re.sub(r"[^a-z0-9]+", "-", self.name.lower()).strip("-")
            slug = base_slug
            counter = 1
            while Authenticator.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"


class AuthenticatorMap(CommonModelNameNotUnique):
    """
    Model for mapping authenticator attributes to AWX objects (users, teams, organizations, roles)
    """

    class Meta:
        app_label = "main"
        ordering = ["authenticator", "order", "name"]

    authenticator = models.ForeignKey(
        Authenticator,
        on_delete=models.CASCADE,
        related_name="authenticator_maps",
        help_text=_("The authenticator this map belongs to."),
    )
    map_type = models.CharField(
        max_length=32,
        choices=AUTHENTICATOR_MAP_TYPE_CHOICES,
        help_text=_("The type of mapping."),
    )
    role = models.CharField(
        max_length=512,
        null=True,
        blank=True,
        default=None,
        help_text=_("The role to assign (for role map type)."),
    )
    team = models.CharField(
        max_length=512,
        null=True,
        blank=True,
        default=None,
        help_text=_("The team to assign (for team map type)."),
    )
    organization = models.CharField(
        max_length=512,
        null=True,
        blank=True,
        default=None,
        help_text=_("The organization to assign (for organization map type)."),
    )
    triggers = JSONBlob(
        default=dict,
        blank=True,
        help_text=_("Trigger conditions for this mapping (JSON format)."),
    )
    order = models.PositiveIntegerField(
        default=1,
        help_text=_(
            "The order in which this map will be evaluated. Lower numbers are evaluated first."
        ),
    )
    revoke = models.BooleanField(
        default=False,
        help_text=_(
            "When enabled, the mapping will be revoked if triggers no longer match."
        ),
    )

    def clean(self):
        super().clean()
        # Validate that appropriate fields are set based on map_type
        if self.map_type == "role" and not self.role:
            raise ValidationError({"role": _("Role is required for role map type.")})
        if self.map_type == "team" and not self.team:
            raise ValidationError({"team": _("Team is required for team map type.")})
        if self.map_type == "organization" and not self.organization:
            raise ValidationError(
                {
                    "organization": _(
                        "Organization is required for organization map type."
                    )
                }
            )

    def __str__(self):
        return (
            f"{self.name} ({self.get_map_type_display()}) for {self.authenticator.name}"
        )


# Authenticator plugin registry and base class
class AuthenticatorPluginBase:
    """Base class for authenticator plugins"""

    type = None
    name = None
    configuration_schema = []
    documentation_url = None

    @classmethod
    def validate_configuration(cls, configuration):
        """Validate configuration and return list of errors"""
        errors = []
        for field in cls.configuration_schema:
            if field.get("required", False) and field["name"] not in configuration:
                errors.append(f"Field '{field['name']}' is required.")
        return errors

    @classmethod
    def get_configuration_schema(cls):
        """Return the configuration schema for this plugin"""
        return cls.configuration_schema


# Plugin registry
_authenticator_plugins = {}


def register_authenticator_plugin(plugin_class):
    """Register an authenticator plugin"""
    _authenticator_plugins[plugin_class.type] = plugin_class
    return plugin_class


def get_authenticator_plugin(plugin_type):
    """Get an authenticator plugin by type"""
    return _authenticator_plugins.get(plugin_type)


def get_all_authenticator_plugins():
    """Get all registered authenticator plugins"""
    return list(_authenticator_plugins.values())


# Built-in plugins
@register_authenticator_plugin
class LDAPAuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.ldap"
    name = "LDAP"
    documentation_url = "https://docs.ansible.com/automation-controller/latest/html/administration/ldap_auth.html"
    configuration_schema = [
        {
            "name": "SERVER_URI",
            "ui_field_label": "LDAP Server URI",
            "help_text": "URI to connect to LDAP server (e.g., ldap://ldap.example.com:389 or ldaps://ldap.example.com:636)",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "BIND_DN",
            "ui_field_label": "LDAP Bind DN",
            "help_text": "DN (Distinguished Name) of user to bind for all search queries.",
            "type": "string",
            "required": False,
            "default": "",
        },
        {
            "name": "BIND_PASSWORD",
            "ui_field_label": "LDAP Bind Password",
            "help_text": "Password used to bind LDAP user account.",
            "type": "string",
            "required": False,
            "default": "",
        },
        {
            "name": "USER_SEARCH",
            "ui_field_label": "LDAP User Search",
            "help_text": "LDAP search query to find users.",
            "type": "list",
            "required": False,
            "default": [],
        },
        {
            "name": "USER_DN_TEMPLATE",
            "ui_field_label": "LDAP User DN Template",
            "help_text": "Alternative to user search; template for user DN.",
            "type": "string",
            "required": False,
            "default": "",
        },
        {
            "name": "GROUP_SEARCH",
            "ui_field_label": "LDAP Group Search",
            "help_text": "LDAP search query to find groups.",
            "type": "list",
            "required": False,
            "default": [],
        },
        {
            "name": "GROUP_TYPE",
            "ui_field_label": "LDAP Group Type",
            "help_text": "The type of LDAP group.",
            "type": "string",
            "required": False,
            "default": "MemberDNGroupType",
            "choices": {
                "MemberDNGroupType": "MemberDNGroupType",
                "NestedMemberDNGroupType": "NestedMemberDNGroupType",
                "PosixGroupType": "PosixGroupType",
                "GroupOfNamesType": "GroupOfNamesType",
                "NestedGroupOfNamesType": "NestedGroupOfNamesType",
                "ActiveDirectoryGroupType": "ActiveDirectoryGroupType",
                "NestedActiveDirectoryGroupType": "NestedActiveDirectoryGroupType",
                "OrganizationalRoleGroupType": "OrganizationalRoleGroupType",
                "NestedOrganizationalRoleGroupType": "NestedOrganizationalRoleGroupType",
            },
        },
        {
            "name": "START_TLS",
            "ui_field_label": "Start TLS",
            "help_text": "Whether to enable TLS when the connection is not using SSL.",
            "type": "boolean",
            "required": False,
            "default": False,
        },
        {
            "name": "CONNECTION_OPTIONS",
            "ui_field_label": "LDAP Connection Options",
            "help_text": "Additional LDAP connection options.",
            "type": "object",
            "required": False,
            "default": {},
        },
        {
            "name": "USER_ATTR_MAP",
            "ui_field_label": "LDAP User Attribute Map",
            "help_text": "Mapping of user attributes from LDAP to AWX user fields.",
            "type": "object",
            "required": False,
            "default": {},
        },
    ]


@register_authenticator_plugin
class AzureADAuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.azuread"
    name = "Azure AD"
    documentation_url = "https://docs.ansible.com/automation-controller/latest/html/administration/social_auth.html#azure-ad-settings"
    configuration_schema = [
        {
            "name": "OIDC_ENDPOINT",
            "ui_field_label": "OIDC Endpoint",
            "help_text": "The OIDC endpoint URL for Azure AD.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "KEY",
            "ui_field_label": "Application (Client) ID",
            "help_text": "The Application (Client) ID from Azure AD.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "SECRET",
            "ui_field_label": "Client Secret",
            "help_text": "The client secret from Azure AD.",
            "type": "string",
            "required": True,
            "default": "",
        },
    ]


@register_authenticator_plugin
class GitHubAuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.github"
    name = "GitHub"
    documentation_url = "https://docs.ansible.com/automation-controller/latest/html/administration/social_auth.html#github-settings"
    configuration_schema = [
        {
            "name": "KEY",
            "ui_field_label": "GitHub OAuth2 Key",
            "help_text": "The OAuth2 Client ID from GitHub.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "SECRET",
            "ui_field_label": "GitHub OAuth2 Secret",
            "help_text": "The OAuth2 Client Secret from GitHub.",
            "type": "string",
            "required": True,
            "default": "",
        },
    ]


@register_authenticator_plugin
class GitHubOrgAuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.github_org"
    name = "GitHub Organization"
    documentation_url = "https://docs.ansible.com/automation-controller/latest/html/administration/social_auth.html#github-organization-settings"
    configuration_schema = [
        {
            "name": "KEY",
            "ui_field_label": "GitHub OAuth2 Key",
            "help_text": "The OAuth2 Client ID from GitHub.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "SECRET",
            "ui_field_label": "GitHub OAuth2 Secret",
            "help_text": "The OAuth2 Client Secret from GitHub.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "ORGANIZATION_MAP",
            "ui_field_label": "GitHub Organization Name",
            "help_text": "The name of the GitHub organization to authenticate against.",
            "type": "string",
            "required": True,
            "default": "",
        },
    ]


@register_authenticator_plugin
class GitHubTeamAuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.github_team"
    name = "GitHub Team"
    documentation_url = "https://docs.ansible.com/automation-controller/latest/html/administration/social_auth.html#github-team-settings"
    configuration_schema = [
        {
            "name": "KEY",
            "ui_field_label": "GitHub OAuth2 Key",
            "help_text": "The OAuth2 Client ID from GitHub.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "SECRET",
            "ui_field_label": "GitHub OAuth2 Secret",
            "help_text": "The OAuth2 Client Secret from GitHub.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "TEAM_ID",
            "ui_field_label": "GitHub Team ID",
            "help_text": "The ID of the GitHub team to authenticate against.",
            "type": "string",
            "required": True,
            "default": "",
        },
    ]


@register_authenticator_plugin
class GitHubEnterpriseAuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.github_enterprise"
    name = "GitHub Enterprise"
    documentation_url = "https://docs.ansible.com/automation-controller/latest/html/administration/social_auth.html#github-enterprise-settings"
    configuration_schema = [
        {
            "name": "KEY",
            "ui_field_label": "GitHub Enterprise OAuth2 Key",
            "help_text": "The OAuth2 Client ID from GitHub Enterprise.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "SECRET",
            "ui_field_label": "GitHub Enterprise OAuth2 Secret",
            "help_text": "The OAuth2 Client Secret from GitHub Enterprise.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "URL",
            "ui_field_label": "GitHub Enterprise URL",
            "help_text": "The URL for your GitHub Enterprise instance.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "API_URL",
            "ui_field_label": "GitHub Enterprise API URL",
            "help_text": "The API URL for your GitHub Enterprise instance.",
            "type": "string",
            "required": True,
            "default": "",
        },
    ]


@register_authenticator_plugin
class GitHubEnterpriseOrgAuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.github_enterprise_org"
    name = "GitHub Enterprise Organization"
    documentation_url = "https://docs.ansible.com/automation-controller/latest/html/administration/social_auth.html#github-enterprise-organization-settings"
    configuration_schema = [
        {
            "name": "KEY",
            "ui_field_label": "GitHub Enterprise OAuth2 Key",
            "help_text": "The OAuth2 Client ID from GitHub Enterprise.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "SECRET",
            "ui_field_label": "GitHub Enterprise OAuth2 Secret",
            "help_text": "The OAuth2 Client Secret from GitHub Enterprise.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "URL",
            "ui_field_label": "GitHub Enterprise URL",
            "help_text": "The URL for your GitHub Enterprise instance.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "API_URL",
            "ui_field_label": "GitHub Enterprise API URL",
            "help_text": "The API URL for your GitHub Enterprise instance.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "ORGANIZATION_MAP",
            "ui_field_label": "Organization Name",
            "help_text": "The name of the GitHub Enterprise organization to authenticate against.",
            "type": "string",
            "required": True,
            "default": "",
        },
    ]


@register_authenticator_plugin
class GitHubEnterpriseTeamAuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.github_enterprise_team"
    name = "GitHub Enterprise Team"
    documentation_url = "https://docs.ansible.com/automation-controller/latest/html/administration/social_auth.html#github-enterprise-team-settings"
    configuration_schema = [
        {
            "name": "KEY",
            "ui_field_label": "GitHub Enterprise OAuth2 Key",
            "help_text": "The OAuth2 Client ID from GitHub Enterprise.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "SECRET",
            "ui_field_label": "GitHub Enterprise OAuth2 Secret",
            "help_text": "The OAuth2 Client Secret from GitHub Enterprise.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "URL",
            "ui_field_label": "GitHub Enterprise URL",
            "help_text": "The URL for your GitHub Enterprise instance.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "API_URL",
            "ui_field_label": "GitHub Enterprise API URL",
            "help_text": "The API URL for your GitHub Enterprise instance.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "TEAM_ID",
            "ui_field_label": "Team ID",
            "help_text": "The ID of the GitHub Enterprise team to authenticate against.",
            "type": "string",
            "required": True,
            "default": "",
        },
    ]


@register_authenticator_plugin
class GoogleOAuth2AuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.google_oauth2"
    name = "Google OAuth2"
    documentation_url = "https://docs.ansible.com/automation-controller/latest/html/administration/social_auth.html#google-oauth2-settings"
    configuration_schema = [
        {
            "name": "KEY",
            "ui_field_label": "Google OAuth2 Key",
            "help_text": "The OAuth2 Client ID from Google.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "SECRET",
            "ui_field_label": "Google OAuth2 Secret",
            "help_text": "The OAuth2 Client Secret from Google.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "WHITELISTED_DOMAINS",
            "ui_field_label": "Allowed Domains",
            "help_text": "A list of domains to allow authentication from.",
            "type": "list",
            "required": False,
            "default": [],
        },
    ]


@register_authenticator_plugin
class KeycloakAuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.keycloak"
    name = "Keycloak"
    documentation_url = "https://www.keycloak.org/documentation"
    configuration_schema = [
        {
            "name": "KEY",
            "ui_field_label": "Client ID",
            "help_text": "The OIDC Client ID from Keycloak.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "SECRET",
            "ui_field_label": "Client Secret",
            "help_text": "The OIDC Client Secret from Keycloak.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "PUBLIC_KEY",
            "ui_field_label": "Keycloak Public Key",
            "help_text": "RS256 Public Key provided by Keycloak.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "ACCESS_TOKEN_URL",
            "ui_field_label": "Access Token URL",
            "help_text": "The URL to obtain access tokens.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "AUTHORIZATION_URL",
            "ui_field_label": "Authorization URL",
            "help_text": "The URL to obtain user authorization.",
            "type": "string",
            "required": True,
            "default": "",
        },
    ]


@register_authenticator_plugin
class OIDCAuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.oidc"
    name = "Generic OIDC"
    documentation_url = "https://openid.net/connect/"
    configuration_schema = [
        {
            "name": "KEY",
            "ui_field_label": "Client ID",
            "help_text": "The OIDC Client ID.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "SECRET",
            "ui_field_label": "Client Secret",
            "help_text": "The OIDC Client Secret.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "OIDC_ENDPOINT",
            "ui_field_label": "OIDC Provider URL",
            "help_text": "The base URL of the OIDC provider.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "VERIFY_SSL",
            "ui_field_label": "Verify SSL",
            "help_text": "Verify SSL certificates when connecting to OIDC provider.",
            "type": "boolean",
            "required": False,
            "default": True,
        },
    ]


@register_authenticator_plugin
class SAMLAuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.saml"
    name = "SAML"
    documentation_url = "https://docs.ansible.com/automation-controller/latest/html/administration/social_auth.html#saml-settings"
    configuration_schema = [
        {
            "name": "SP_ENTITY_ID",
            "ui_field_label": "Service Provider Entity ID",
            "help_text": "The application-defined unique identifier used as the audience of the SAML service provider configuration.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "SP_PUBLIC_CERT",
            "ui_field_label": "Service Provider Public Certificate",
            "help_text": "The certificate used to sign SAML assertions.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "SP_PRIVATE_KEY",
            "ui_field_label": "Service Provider Private Key",
            "help_text": "The private key to sign SAML assertions.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "IDP_URL",
            "ui_field_label": "IdP Login URL",
            "help_text": "The URL where the user is redirected for login.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "IDP_ENTITY_ID",
            "ui_field_label": "IdP Entity ID",
            "help_text": "The entity ID provided by the identity provider.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "IDP_X509_CERT",
            "ui_field_label": "IdP X509 Certificate",
            "help_text": "The public X509 certificate used to validate SAML assertions.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "IDP_ATTR_EMAIL",
            "ui_field_label": "Email Attribute",
            "help_text": "The SAML attribute that maps to email.",
            "type": "string",
            "required": False,
            "default": "email",
        },
        {
            "name": "IDP_ATTR_USERNAME",
            "ui_field_label": "Username Attribute",
            "help_text": "The SAML attribute that maps to username.",
            "type": "string",
            "required": False,
            "default": "username",
        },
        {
            "name": "IDP_ATTR_FIRST_NAME",
            "ui_field_label": "First Name Attribute",
            "help_text": "The SAML attribute that maps to first name.",
            "type": "string",
            "required": False,
            "default": "first_name",
        },
        {
            "name": "IDP_ATTR_LAST_NAME",
            "ui_field_label": "Last Name Attribute",
            "help_text": "The SAML attribute that maps to last name.",
            "type": "string",
            "required": False,
            "default": "last_name",
        },
    ]


@register_authenticator_plugin
class TACACSAuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.tacacs"
    name = "TACACS+"
    documentation_url = "https://docs.ansible.com/automation-controller/latest/html/administration/ent_auth.html#tacacs-authentication"
    configuration_schema = [
        {
            "name": "HOST",
            "ui_field_label": "TACACS+ Server",
            "help_text": "The hostname or IP address of the TACACS+ server.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "PORT",
            "ui_field_label": "TACACS+ Port",
            "help_text": "The port of the TACACS+ server.",
            "type": "integer",
            "required": False,
            "default": 49,
        },
        {
            "name": "SECRET",
            "ui_field_label": "TACACS+ Secret",
            "help_text": "The shared secret for TACACS+ authentication.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "AUTH_PROTOCOL",
            "ui_field_label": "Authentication Protocol",
            "help_text": "The protocol used for authentication.",
            "type": "string",
            "required": False,
            "default": "ascii",
            "choices": {
                "ascii": "ASCII",
                "pap": "PAP",
            },
        },
        {
            "name": "SESSION_TIMEOUT",
            "ui_field_label": "Session Timeout",
            "help_text": "The session timeout in seconds.",
            "type": "integer",
            "required": False,
            "default": 5,
        },
    ]


@register_authenticator_plugin
class RADIUSAuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.radius"
    name = "RADIUS"
    documentation_url = "https://docs.ansible.com/automation-controller/latest/html/administration/ent_auth.html#radius-authentication"
    configuration_schema = [
        {
            "name": "SERVER",
            "ui_field_label": "RADIUS Server",
            "help_text": "The hostname or IP address of the RADIUS server.",
            "type": "string",
            "required": True,
            "default": "",
        },
        {
            "name": "PORT",
            "ui_field_label": "RADIUS Port",
            "help_text": "The port of the RADIUS server.",
            "type": "integer",
            "required": False,
            "default": 1812,
        },
        {
            "name": "SECRET",
            "ui_field_label": "RADIUS Secret",
            "help_text": "The shared secret for RADIUS authentication.",
            "type": "string",
            "required": True,
            "default": "",
        },
    ]


@register_authenticator_plugin
class LocalAuthenticatorPlugin(AuthenticatorPluginBase):
    type = "ansible_base.authentication.authenticator_plugins.local"
    name = "Local"
    documentation_url = ""
    configuration_schema = []
