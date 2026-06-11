from django.db import models
from django.contrib.auth.models import User


# ─────────────────────────────────────────────────────────────
# 1. ADMINS  (extends Django's built-in User)
# ─────────────────────────────────────────────────────────────

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('main_admin', 'Main Admin'),
        ('editor',     'Editor'),
        ('viewer',     'Viewer'),
    ]

    user           = models.OneToOneField(User, on_delete=models.CASCADE, related_name='userprofile')
    role           = models.CharField(max_length=20, choices=ROLE_CHOICES, default='viewer')
    plain_password = models.CharField(max_length=128, null=True, blank=True)
    status         = models.CharField(
        max_length=20,
        choices=[('active', 'Active'), ('disabled', 'Disabled')],
        default='active'
    )
    scoring_mode   = models.CharField(
        max_length=20,
        choices=[('rule_base', 'Rule-Based'), ('ml_model', 'ML-Model')],
        default='rule_base'
    )
    # Which admin created this account
    created_by     = models.ForeignKey(
        'self',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='created_admins'
    )

    class Meta:
        db_table = 'admins'

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"


# ─────────────────────────────────────────────────────────────
# 2. INSTITUTIONS
# ─────────────────────────────────────────────────────────────

class Institution(models.Model):
    CATEGORY_CHOICES = [
        ('Engineering',      'Engineering'),
        ('Arts_and_Science', 'Arts and Science'),
    ]
    LEVEL_CHOICES = [
        ('Low',    'Low'),
        ('Medium', 'Medium'),
        ('High',   'High'),
    ]

    institution_id  = models.AutoField(primary_key=True)
    college_name    = models.CharField(max_length=255)
    college_url     = models.URLField(unique=True, max_length=500)
    district        = models.CharField(max_length=100, null=True, blank=True)
    category        = models.CharField(max_length=50, choices=CATEGORY_CHOICES, null=True, blank=True)
    score           = models.FloatField(null=True, blank=True)
    maturity        = models.CharField(max_length=20, choices=LEVEL_CHOICES, null=True, blank=True)
    priority        = models.CharField(max_length=20, choices=LEVEL_CHOICES, null=True, blank=True)
    score_breakdown = models.JSONField(null=True, blank=True)
    is_analyzed     = models.BooleanField(default=False)
    last_updated    = models.DateTimeField(auto_now=True)
    created_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'institutions'

    def __str__(self):
        return self.college_name


# ─────────────────────────────────────────────────────────────
# 3. DEPARTMENTS
# ─────────────────────────────────────────────────────────────

class Department(models.Model):
    TYPE_CHOICES = [
        ('Engineering',      'Engineering'),
        ('Arts_and_Science', 'Arts and Science'),
    ]

    department_id   = models.AutoField(primary_key=True)
    institution     = models.ForeignKey(Institution, on_delete=models.CASCADE, related_name='departments')
    department_name = models.CharField(max_length=255)
    department_type = models.CharField(max_length=50, choices=TYPE_CHOICES, null=True, blank=True)

    class Meta:
        db_table = 'departments'
        constraints = [
            models.UniqueConstraint(fields=['institution', 'department_name'], name='unique_institution_department')
        ]

    def __str__(self):
        return f"{self.department_name} — {self.institution.college_name}"


# ─────────────────────────────────────────────────────────────
# 4. FACULTY CONTACTS
# ─────────────────────────────────────────────────────────────

class FacultyContact(models.Model):
    faculty_id    = models.AutoField(primary_key=True)
    institution   = models.ForeignKey(Institution, on_delete=models.CASCADE, related_name='faculty_contacts')
    department    = models.ForeignKey(Department,  on_delete=models.CASCADE, related_name='faculty')
    faculty_name  = models.CharField(max_length=255)
    designation   = models.CharField(max_length=255, null=True, blank=True)
    qualification = models.CharField(max_length=255, null=True, blank=True)
    email         = models.EmailField(null=True, blank=True)
    phone_number  = models.CharField(max_length=50, null=True, blank=True)

    class Meta:
        db_table = 'faculty_contacts'

    def __str__(self):
        return self.faculty_name


# ─────────────────────────────────────────────────────────────
# 5. PLACEMENT OFFICERS  (OneToOne — one officer per college)
# ─────────────────────────────────────────────────────────────

class PlacementOfficer(models.Model):
    placement_id  = models.AutoField(primary_key=True)
    institution   = models.OneToOneField(Institution, on_delete=models.CASCADE, related_name='placement_officer')
    officer_name  = models.CharField(max_length=255)
    qualification = models.CharField(max_length=255, null=True, blank=True)
    email         = models.EmailField(null=True, blank=True)
    phone_number  = models.CharField(max_length=50, null=True, blank=True)

    class Meta:
        db_table = 'placement_officers'

    def __str__(self):
        return f"{self.officer_name} — {self.institution.college_name}"


# ─────────────────────────────────────────────────────────────
# 6. SCRAPE JOBS  (persistent job history)
# ─────────────────────────────────────────────────────────────

class ScrapeJob(models.Model):
    INPUT_TYPE_CHOICES = [
        ('csv',    'CSV Batch'),
        ('single', 'Single College'),
    ]
    STATUS_CHOICES = [
        ('pending',   'Pending'),
        ('running',   'Running'),
        ('completed', 'Completed'),
        ('failed',    'Failed'),
    ]

    job_id        = models.AutoField(primary_key=True)
    input_type    = models.CharField(max_length=10, choices=INPUT_TYPE_CHOICES, default='single')
    college_name  = models.CharField(max_length=255, null=True, blank=True)
    college_url   = models.TextField(null=True, blank=True)
    institution   = models.ForeignKey(
        Institution, null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='scrape_jobs'
    )
    status        = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    faculty_found = models.IntegerField(default=0)
    depts_found   = models.IntegerField(default=0)
    score_after   = models.FloatField(null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)
    started_at    = models.DateTimeField(null=True, blank=True)
    finished_at   = models.DateTimeField(null=True, blank=True)
    created_by    = models.ForeignKey(
        User, null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='scrape_jobs'
    )
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'scrape_jobs'
        ordering = ['-created_at']

    def __str__(self):
        return f"Job #{self.job_id} — {self.college_name} [{self.status}]"
