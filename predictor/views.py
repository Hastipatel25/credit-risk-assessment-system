import os
import base64
from io import BytesIO

import numpy as np
import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.contrib import messages

from .forms import RiskAssessmentForm
from .models import RiskAssessment


# Categorical mappings — MUST match train_model.py exactly
CATEGORICAL_MAPPINGS = {
    'person_home_ownership': {'RENT': 0, 'OWN': 1, 'MORTGAGE': 2, 'OTHER': 3},
    'loan_grade': {'A': 0, 'B': 1, 'C': 2, 'D': 3, 'E': 4, 'F': 5, 'G': 6},
    'cb_person_default_on_file': {'N': 0, 'Y': 1},
    'loan_intent': {
        'PERSONAL': 0,
        'EDUCATION': 1,
        'MEDICAL': 2,
        'VENTURE': 3,
        'HOMEIMPROVEMENT': 4,
        'DEBTCONSOLIDATION': 5,
    },
}


def _generate_advice(risk_level, loan_percent_income, default_on_file,
                     cred_hist_length, emp_length, loan_int_rate, loan_grade):
    """Generate personalized advice based on risk level and specific factors."""
    advice_parts = []

    # Overall risk summary
    if risk_level == 'LOW':
        advice_parts.append(
            "✅ Great news! Your credit risk assessment indicates a LOW risk level. "
            "You have a strong financial profile and are likely to be approved for this loan."
        )
    elif risk_level == 'MEDIUM':
        advice_parts.append(
            "⚠️ Your credit risk assessment indicates a MEDIUM risk level. "
            "While you may still be approved, there are areas where you can improve "
            "your financial profile to secure better loan terms."
        )
    else:
        advice_parts.append(
            "🔴 Your credit risk assessment indicates a HIGH risk level. "
            "Loan approval may be challenging. Please review the following "
            "recommendations carefully to improve your chances."
        )

    # Factor-specific advice
    if loan_percent_income > 30:
        advice_parts.append(
            f"📊 Your loan-to-income ratio is {loan_percent_income:.1f}%, which is above "
            "the recommended 30% threshold. Consider reducing the loan amount or increasing "
            "your income before applying. A lower ratio demonstrates better ability to "
            "manage repayments."
        )

    if default_on_file == 'Y':
        advice_parts.append(
            "📋 Your credit history shows a previous default. This significantly impacts "
            "your risk assessment. Focus on rebuilding your credit by making timely payments "
            "on existing obligations. Consider waiting until the default is older before "
            "applying for a new loan."
        )

    if cred_hist_length < 3:
        advice_parts.append(
            f"📅 Your credit history length is {cred_hist_length:.1f} years, which is "
            "relatively short (less than 3 years). Lenders prefer applicants with longer "
            "credit histories. Continue building your credit over time by maintaining "
            "active credit accounts in good standing."
        )

    if emp_length < 2:
        advice_parts.append(
            f"💼 Your employment length is {emp_length:.1f} years, which is less than "
            "2 years. Longer employment tenure demonstrates stability and may improve "
            "your loan terms. Consider waiting until you have more job tenure before "
            "applying for major loans."
        )

    if loan_int_rate > 15:
        advice_parts.append(
            f"💰 The interest rate of {loan_int_rate:.2f}% is relatively high. "
            "Consider improving your credit score or exploring different lenders to "
            "secure a lower interest rate. Even a small reduction in rate can save "
            "significant money over the loan term."
        )

    if loan_grade in ('E', 'F', 'G'):
        advice_parts.append(
            f"📉 Your loan grade is '{loan_grade}', which is in the lower tier. "
            "Work on improving your credit score, reducing existing debt, and maintaining "
            "a consistent payment history to qualify for better loan grades."
        )

    # General recommendations
    if risk_level in ('MEDIUM', 'HIGH'):
        advice_parts.append(
            "💡 General Recommendations:\n"
            "  • Reduce existing debt to lower your debt-to-income ratio\n"
            "  • Ensure all current bills and EMIs are paid on time\n"
            "  • Avoid applying for multiple loans simultaneously\n"
            "  • Consider a secured loan option if unsecured loan is denied\n"
            "  • Explore options with a co-applicant or guarantor"
        )

    return "\n\n".join(advice_parts)


def home(request):
    """Home view: display form and handle credit risk prediction."""
    if request.method == 'POST':
        form = RiskAssessmentForm(request.POST)
        if not form.is_valid():
            return render(request, 'home.html', {'form': form})

        # Extract form data
        name = form.cleaned_data['name']
        person_age = form.cleaned_data['person_age']
        person_income = form.cleaned_data['person_income']
        person_home_ownership = form.cleaned_data['person_home_ownership']
        person_emp_length = form.cleaned_data['person_emp_length']
        loan_intent_val = form.cleaned_data['loan_intent']
        loan_grade_val = form.cleaned_data['loan_grade']
        loan_amnt = form.cleaned_data['loan_amnt']
        loan_int_rate = form.cleaned_data['loan_int_rate']
        loan_percent_income = form.cleaned_data['loan_percent_income']
        cb_person_default_on_file = form.cleaned_data['cb_person_default_on_file']
        cb_person_cred_hist_length = form.cleaned_data['cb_person_cred_hist_length']

        # Apply categorical mappings
        home_ownership_encoded = CATEGORICAL_MAPPINGS['person_home_ownership'][person_home_ownership]
        loan_intent_encoded = CATEGORICAL_MAPPINGS['loan_intent'][loan_intent_val]
        loan_grade_encoded = CATEGORICAL_MAPPINGS['loan_grade'][loan_grade_val]
        default_on_file_encoded = CATEGORICAL_MAPPINGS['cb_person_default_on_file'][cb_person_default_on_file]

        # Build feature array in EXACT order matching training
        # Order: [person_age, person_income, person_home_ownership, person_emp_length,
        #         loan_intent, loan_grade, loan_amnt, loan_int_rate,
        #         loan_percent_income, cb_person_default_on_file, cb_person_cred_hist_length]
        features = np.array([[
            person_age,
            person_income,
            home_ownership_encoded,
            person_emp_length,
            loan_intent_encoded,
            loan_grade_encoded,
            loan_amnt,
            loan_int_rate,
            loan_percent_income,
            default_on_file_encoded,
            cb_person_cred_hist_length,
        ]])

        # Load model
        model_path = os.path.join(settings.BASE_DIR, 'predictor', 'model.pkl')
        encoders_path = os.path.join(settings.BASE_DIR, 'predictor', 'encoders.pkl')

        try:
            model = joblib.load(model_path)
        except FileNotFoundError:
            messages.error(
                request,
                "The prediction model file was not found. Please run the training "
                "script first: python predictor/train_model.py"
            )
            return render(request, 'home.html', {'form': form})

        try:
            encoders = joblib.load(encoders_path)
        except FileNotFoundError:
            messages.error(
                request,
                "The encoders file was not found. Please run the training "
                "script first: python predictor/train_model.py"
            )
            return render(request, 'home.html', {'form': form})

        # Run prediction
        try:
            import pandas as pd
            features_df = pd.DataFrame(features, columns=encoders['feature_columns'])
            proba = model.predict_proba(features_df)
            probability = proba[0][1]
        except Exception as e:
            messages.error(
                request,
                f"An error occurred during prediction: {str(e)}. "
                "Please verify that the model was trained correctly."
            )
            return render(request, 'home.html', {'form': form})

        # Categorize risk level
        if probability <= 0.40:
            risk_level = 'LOW'
        elif probability <= 0.70:
            risk_level = 'MEDIUM'
        else:
            risk_level = 'HIGH'

        # Generate personalized advice
        advice_text = _generate_advice(
            risk_level=risk_level,
            loan_percent_income=loan_percent_income,
            default_on_file=cb_person_default_on_file,
            cred_hist_length=cb_person_cred_hist_length,
            emp_length=person_emp_length,
            loan_int_rate=loan_int_rate,
            loan_grade=loan_grade_val,
        )

        # Save to database
        assessment = RiskAssessment.objects.create(
            name=name,
            age=person_age,
            income=person_income,
            home_ownership=person_home_ownership,
            emp_length=person_emp_length,
            loan_intent=loan_intent_val,
            loan_grade=loan_grade_val,
            loan_amnt=loan_amnt,
            loan_int_rate=loan_int_rate,
            loan_percent_income=loan_percent_income,
            cb_person_default_on_file=cb_person_default_on_file,
            cb_person_cred_hist_length=cb_person_cred_hist_length,
            predicted_risk=risk_level,
            default_probability=round(probability * 100, 2),
            advice_text=advice_text,
        )

        return redirect('predictor:result', pk=assessment.pk)

    else:
        form = RiskAssessmentForm()

    return render(request, 'home.html', {'form': form})


def result(request, pk):
    """Display the prediction result for a specific assessment."""
    assessment = get_object_or_404(RiskAssessment, pk=pk)

    # Determine risk class for CSS styling
    risk_class_map = {
        'LOW': 'low-risk',
        'MEDIUM': 'medium-risk',
        'HIGH': 'high-risk',
    }
    risk_class = risk_class_map.get(assessment.predicted_risk, 'medium-risk')

    # Load encoders to get dataset average
    encoders_path = os.path.join(settings.BASE_DIR, 'predictor', 'encoders.pkl')
    dataset_avg = 0.17  # default fallback
    try:
        encoders = joblib.load(encoders_path)
        dataset_avg = encoders.get('dataset_avg_loan_percent_income', 0.17)
    except (FileNotFoundError, Exception):
        pass

    # Generate comparison bar chart
    chart_base64 = ''
    try:
        fig, ax = plt.subplots(figsize=(8, 4))

        categories = ['Your Loan/Income %', 'Dataset Average %']
        values = [assessment.loan_percent_income, dataset_avg * 100 if dataset_avg < 1 else dataset_avg]

        # Color based on risk level
        color_map = {
            'LOW': ['#28a745', '#6c757d'],
            'MEDIUM': ['#ffc107', '#6c757d'],
            'HIGH': ['#dc3545', '#6c757d'],
        }
        colors = color_map.get(assessment.predicted_risk, ['#007bff', '#6c757d'])

        bars = ax.bar(categories, values, color=colors, width=0.5, edgecolor='white', linewidth=1.5)

        # Add value labels on bars
        for bar, val in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                bar.get_height() + 0.5,
                f'{val:.2f}%',
                ha='center',
                va='bottom',
                fontweight='bold',
                fontsize=12,
            )

        ax.set_ylabel('Loan as % of Income', fontsize=12)
        ax.set_title('Your Loan-to-Income Ratio vs Dataset Average', fontsize=14, fontweight='bold')
        ax.set_ylim(0, max(values) * 1.3 if max(values) > 0 else 10)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(axis='x', labelsize=11)
        ax.tick_params(axis='y', labelsize=10)

        plt.tight_layout()

        # Save to buffer and encode to base64
        buffer = BytesIO()
        fig.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
        buffer.seek(0)
        chart_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        buffer.close()
        plt.close(fig)
    except Exception:
        chart_base64 = ''

    context = {
        'assessment': assessment,
        'chart_base64': chart_base64,
        'risk_class': risk_class,
    }
    return render(request, 'result.html', context)


def history(request):
    """Display history of all past risk assessments."""
    assessments = RiskAssessment.objects.all().order_by('-created_at')
    return render(request, 'history.html', {'assessments': assessments})
