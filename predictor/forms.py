from django import forms


class RiskAssessmentForm(forms.Form):
    HOME_OWNERSHIP_CHOICES = [
        ('', 'Select Home Ownership'),
        ('RENT', 'Rent'),
        ('OWN', 'Own'),
        ('MORTGAGE', 'Mortgage'),
        ('OTHER', 'Other'),
    ]

    LOAN_INTENT_CHOICES = [
        ('', 'Select Loan Intent'),
        ('PERSONAL', 'Personal'),
        ('EDUCATION', 'Education'),
        ('MEDICAL', 'Medical'),
        ('VENTURE', 'Venture'),
        ('HOMEIMPROVEMENT', 'Home Improvement'),
        ('DEBTCONSOLIDATION', 'Debt Consolidation'),
    ]

    LOAN_GRADE_CHOICES = [
        ('', 'Select Loan Grade'),
        ('A', 'A'),
        ('B', 'B'),
        ('C', 'C'),
        ('D', 'D'),
        ('E', 'E'),
        ('F', 'F'),
        ('G', 'G'),
    ]

    DEFAULT_CHOICES = [
        ('', 'Select'),
        ('Y', 'Yes'),
        ('N', 'No'),
    ]

    name = forms.CharField(
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your name (optional)',
        }),
    )

    person_age = forms.IntegerField(
        min_value=18,
        max_value=100,
        label='Age',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter age (18-100)',
        }),
    )

    person_income = forms.FloatField(
        min_value=50000,
        label='Annual Income (₹)',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter annual income (min ₹50,000)',
        }),
    )

    person_home_ownership = forms.ChoiceField(
        choices=HOME_OWNERSHIP_CHOICES,
        label='Home Ownership',
        widget=forms.Select(attrs={
            'class': 'form-select',
        }),
    )

    person_emp_length = forms.FloatField(
        min_value=0,
        max_value=50,
        label='Employment Length (years)',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter employment length in years (0-50)',
        }),
    )

    loan_intent = forms.ChoiceField(
        choices=LOAN_INTENT_CHOICES,
        label='Loan Intent',
        widget=forms.Select(attrs={
            'class': 'form-select',
        }),
    )

    loan_grade = forms.ChoiceField(
        choices=LOAN_GRADE_CHOICES,
        label='Loan Grade',
        widget=forms.Select(attrs={
            'class': 'form-select',
        }),
    )

    loan_amnt = forms.FloatField(
        min_value=1000,
        label='Loan Amount (₹)',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter loan amount (min ₹1,000)',
        }),
    )

    loan_int_rate = forms.FloatField(
        min_value=0,
        max_value=40,
        label='Interest Rate (%)',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter interest rate (0-40%)',
            'step': '0.01',
        }),
    )

    loan_percent_income = forms.FloatField(
        min_value=0,
        max_value=100,
        label='Loan as % of Income',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter loan as percentage of income (0-100)',
            'step': '0.01',
        }),
    )

    cb_person_default_on_file = forms.ChoiceField(
        choices=DEFAULT_CHOICES,
        label='Historical Default',
        widget=forms.Select(attrs={
            'class': 'form-select',
        }),
    )

    cb_person_cred_hist_length = forms.FloatField(
        min_value=0,
        max_value=50,
        label='Credit History Length (years)',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter credit history length in years (0-50)',
        }),
    )
