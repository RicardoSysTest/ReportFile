from django.db import models

class TestResult(models.Model):
    VERDICT_CHOICES = [('Passed','Passed'),('Failed','Failed'),('NoResult','NoResult')]
    project_area = models.CharField(max_length=200, blank=True, null=True)
    str_req_sdd_id = models.BigIntegerField()
    asil = models.CharField(max_length=200, blank=True, null=True)
    safety_maturity_level = models.CharField(max_length=200, blank=True, null=True)
    state = models.CharField(max_length=200, blank=True, null=True)
    module_id = models.BigIntegerField(blank=True, null=True)
    module = models.CharField(max_length=200, blank=True, null=True)
    component = models.CharField(max_length=200, blank=True, null=True)
    url = models.URLField(max_length=500, blank=True, null=True)
    project_variants = models.CharField(max_length=200, blank=True, null=True)
    pv_restriction = models.CharField(max_length=200, blank=True, null=True)
    custom_attribute_1 = models.CharField(max_length=200, blank=True, null=True)
    requirement_binding = models.CharField(max_length=200, blank=True, null=True)
    stakeholder_module_id = models.CharField(max_length=200, blank=True, null=True)
    stakeholder_module = models.CharField(max_length=200, blank=True, null=True)
    name = models.TextField(blank=True, null=True)
    external_type = models.CharField(max_length=200, blank=True, null=True)
    verification_criteria = models.CharField(max_length=500, blank=True, null=True)
    type = models.CharField(max_length=200, blank=True, null=True)
    foreign_id = models.CharField(max_length=200, blank=True, null=True)
    verdict = models.CharField(max_length=50, choices=VERDICT_CHOICES, blank=True, null=True)
    comments = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['str_req_sdd_id']

    def __str__(self):
        return f"{self.str_req_sdd_id} - {self.verdict}"
