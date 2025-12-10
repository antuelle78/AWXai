# Generated migration for performance optimization indexes
from django.db import migrations, models


class Migration(migrations.Migration):
    """
    Add database indexes to improve query performance for commonly filtered/sorted fields.
    These indexes target the most frequently accessed fields identified during performance analysis.
    """

    dependencies = [
        ("main", "0204_squashed_deletions"),
    ]

    operations = [
        # Index for UnifiedJob execution_node - frequently filtered for job routing
        migrations.AddIndex(
            model_name="unifiedjob",
            index=models.Index(
                fields=["execution_node"], name="main_unifie_executi_idx"
            ),
        ),
        # Index for UnifiedJob controller_node - frequently filtered for job distribution
        migrations.AddIndex(
            model_name="unifiedjob",
            index=models.Index(
                fields=["controller_node"], name="main_unifie_control_idx"
            ),
        ),
        # Index for UnifiedJob status + created - common query pattern for job lists
        migrations.AddIndex(
            model_name="unifiedjob",
            index=models.Index(
                fields=["status", "-created"], name="main_unifie_status_created_idx"
            ),
        ),
        # Index for ActivityStream timestamp - frequently ordered/filtered
        migrations.AddIndex(
            model_name="activitystream",
            index=models.Index(fields=["-timestamp"], name="main_activi_timesta_idx"),
        ),
        # Index for JobHostSummary host_name - used in lookups and joins
        migrations.AddIndex(
            model_name="jobhostsummary",
            index=models.Index(fields=["host_name"], name="main_jobhos_hostnam_idx"),
        ),
        # Composite index for Host - common query pattern: filter by inventory, order by name
        migrations.AddIndex(
            model_name="host",
            index=models.Index(
                fields=["inventory", "name"], name="main_host_inv_name_idx"
            ),
        ),
        # Index for Host last_job - used in host list serialization
        migrations.AddIndex(
            model_name="host",
            index=models.Index(fields=["last_job"], name="main_host_lastjob_idx"),
        ),
        # Index for Group inventory - frequently filtered
        migrations.AddIndex(
            model_name="group",
            index=models.Index(
                fields=["inventory", "name"], name="main_group_inv_name_idx"
            ),
        ),
        # Index for Job job_template - common filter for job lists
        migrations.AddIndex(
            model_name="job",
            index=models.Index(
                fields=["job_template", "-created"], name="main_job_jt_created_idx"
            ),
        ),
        # Index for JobEvent job + counter - used for event pagination
        migrations.AddIndex(
            model_name="jobevent",
            index=models.Index(
                fields=["job", "counter"], name="main_jobeve_job_counter_idx"
            ),
        ),
        # Index for Schedule next_run - used by scheduler for finding due schedules
        migrations.AddIndex(
            model_name="schedule",
            index=models.Index(
                fields=["enabled", "next_run"], name="main_schedu_enabled_next_idx"
            ),
        ),
    ]
