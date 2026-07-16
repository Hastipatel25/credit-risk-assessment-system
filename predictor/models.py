from django.db import models


class RiskAssessment(models.Model):
    name = models.CharField(max_length=100, blank=True, default='')
    age = models.IntegerField()
    income = models.FloatField()
    home_ownership = models.CharField(max_length=20)
    emp_length = models.FloatField()
    loan_intent = models.CharField(max_length=30)
    loan_grade = models.CharField(max_length=5)
    loan_amnt = models.FloatField()
    loan_int_rate = models.FloatField()
    loan_percent_income = models.FloatField()
    cb_person_default_on_file = models.CharField(max_length=5)
    cb_person_cred_hist_length = models.FloatField()
    predicted_risk = models.CharField(max_length=10)
    default_probability = models.FloatField()
    advice_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.name or "Applicant"} - {self.predicted_risk} ({self.created_at.strftime("%Y-%m-%d")})'

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Risk Assessment'
        verbose_name_plural = 'Risk Assessments'
