from django.contrib import admin
from .models import RiskAssessment


@admin.register(RiskAssessment)
class RiskAssessmentAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'age',
        'income',
        'loan_amnt',
        'predicted_risk',
        'default_probability',
        'created_at',
    )
    list_filter = ('predicted_risk', 'created_at')
    search_fields = ('name',)
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
