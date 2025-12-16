# Generated migration for Authenticator and AuthenticatorMap models

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import awx.main.fields


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("main", "0205_performance_indexes"),
    ]

    operations = [
        migrations.CreateModel(
            name="Authenticator",
            fields=[
                (
                    "id",
                    models.AutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("created", models.DateTimeField(default=None, editable=False)),
                ("modified", models.DateTimeField(default=None, editable=False)),
                ("description", models.TextField(blank=True, default="")),
                ("name", models.CharField(max_length=512, unique=True)),
                (
                    "type",
                    models.CharField(
                        choices=[
                            (
                                "ansible_base.authentication.authenticator_plugins.ldap",
                                "LDAP",
                            ),
                            (
                                "ansible_base.authentication.authenticator_plugins.azuread",
                                "Azure AD",
                            ),
                            (
                                "ansible_base.authentication.authenticator_plugins.github",
                                "GitHub",
                            ),
                            (
                                "ansible_base.authentication.authenticator_plugins.github_org",
                                "GitHub Organization",
                            ),
                            (
                                "ansible_base.authentication.authenticator_plugins.github_team",
                                "GitHub Team",
                            ),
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
                            (
                                "ansible_base.authentication.authenticator_plugins.keycloak",
                                "Keycloak",
                            ),
                            (
                                "ansible_base.authentication.authenticator_plugins.oidc",
                                "Generic OIDC",
                            ),
                            (
                                "ansible_base.authentication.authenticator_plugins.saml",
                                "SAML",
                            ),
                            (
                                "ansible_base.authentication.authenticator_plugins.tacacs",
                                "TACACS+",
                            ),
                            (
                                "ansible_base.authentication.authenticator_plugins.radius",
                                "RADIUS",
                            ),
                            (
                                "ansible_base.authentication.authenticator_plugins.local",
                                "Local",
                            ),
                        ],
                        help_text="The type of authentication plugin.",
                        max_length=256,
                    ),
                ),
                (
                    "enabled",
                    models.BooleanField(
                        default=True, help_text="Enable or disable this authenticator."
                    ),
                ),
                (
                    "create_objects",
                    models.BooleanField(
                        default=True,
                        help_text="When enabled, users and teams will be automatically created when they authenticate.",
                    ),
                ),
                (
                    "remove_users",
                    models.BooleanField(
                        default=False,
                        help_text="When enabled, users will be removed when they are no longer present in the authentication source.",
                    ),
                ),
                (
                    "configuration",
                    awx.main.fields.JSONBlob(
                        blank=True,
                        default=dict,
                        help_text="Configuration settings for this authenticator (JSON format).",
                    ),
                ),
                (
                    "order",
                    models.PositiveIntegerField(
                        default=1,
                        help_text="The order in which this authenticator will be tried. Lower numbers are tried first.",
                    ),
                ),
                (
                    "slug",
                    models.SlugField(
                        blank=True,
                        help_text="A unique slug identifier for this authenticator.",
                        max_length=256,
                        unique=True,
                    ),
                ),
                (
                    "created_by",
                    models.ForeignKey(
                        default=None,
                        editable=False,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_created+",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    "modified_by",
                    models.ForeignKey(
                        default=None,
                        editable=False,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_modified+",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    "auto_migrate_users_to",
                    models.ForeignKey(
                        blank=True,
                        default=None,
                        help_text="Automatically migrate users from this authenticator to another.",
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="auto_migrate_users_from",
                        to="main.authenticator",
                    ),
                ),
            ],
            options={
                "ordering": ["order", "name"],
            },
        ),
        migrations.CreateModel(
            name="AuthenticatorMap",
            fields=[
                (
                    "id",
                    models.AutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("created", models.DateTimeField(default=None, editable=False)),
                ("modified", models.DateTimeField(default=None, editable=False)),
                ("description", models.TextField(blank=True, default="")),
                ("name", models.CharField(max_length=512)),
                (
                    "map_type",
                    models.CharField(
                        choices=[
                            ("allow", "Allow"),
                            ("is_superuser", "Superuser"),
                            ("role", "Role"),
                            ("organization", "Organization"),
                            ("team", "Team"),
                        ],
                        help_text="The type of mapping.",
                        max_length=32,
                    ),
                ),
                (
                    "role",
                    models.CharField(
                        blank=True,
                        default=None,
                        help_text="The role to assign (for role map type).",
                        max_length=512,
                        null=True,
                    ),
                ),
                (
                    "team",
                    models.CharField(
                        blank=True,
                        default=None,
                        help_text="The team to assign (for team map type).",
                        max_length=512,
                        null=True,
                    ),
                ),
                (
                    "organization",
                    models.CharField(
                        blank=True,
                        default=None,
                        help_text="The organization to assign (for organization map type).",
                        max_length=512,
                        null=True,
                    ),
                ),
                (
                    "triggers",
                    awx.main.fields.JSONBlob(
                        blank=True,
                        default=dict,
                        help_text="Trigger conditions for this mapping (JSON format).",
                    ),
                ),
                (
                    "order",
                    models.PositiveIntegerField(
                        default=1,
                        help_text="The order in which this map will be evaluated. Lower numbers are evaluated first.",
                    ),
                ),
                (
                    "revoke",
                    models.BooleanField(
                        default=False,
                        help_text="When enabled, the mapping will be revoked if triggers no longer match.",
                    ),
                ),
                (
                    "authenticator",
                    models.ForeignKey(
                        help_text="The authenticator this map belongs to.",
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="authenticator_maps",
                        to="main.authenticator",
                    ),
                ),
                (
                    "created_by",
                    models.ForeignKey(
                        default=None,
                        editable=False,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_created+",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    "modified_by",
                    models.ForeignKey(
                        default=None,
                        editable=False,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_modified+",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "ordering": ["authenticator", "order", "name"],
            },
        ),
    ]
