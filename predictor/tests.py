import os
from django.test import TestCase
from django.urls import reverse
from django.conf import settings
from .models import RiskAssessment


class CreditRiskSystemTests(TestCase):
    def test_home_page_status_code_and_template(self):
        """Verify home page renders with correct form fields."""
        response = self.client.get(reverse('predictor:home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')
        
        # Verify fields are in the HTML response
        self.assertContains(response, 'name="name"')
        self.assertContains(response, 'name="person_age"')
        self.assertContains(response, 'name="person_income"')
        self.assertContains(response, 'name="person_home_ownership"')
        self.assertContains(response, 'name="person_emp_length"')
        self.assertContains(response, 'name="loan_intent"')
        self.assertContains(response, 'name="loan_grade"')
        self.assertContains(response, 'name="loan_amnt"')
        self.assertContains(response, 'name="loan_int_rate"')
        self.assertContains(response, 'name="loan_percent_income"')
        self.assertContains(response, 'name="cb_person_default_on_file"')
        self.assertContains(response, 'name="cb_person_cred_hist_length"')

    def test_prediction_and_redirect(self):
        """Verify form submission executes prediction and redirects to result."""
        # Double check model and encoders exist before running post test
        model_path = os.path.join(settings.BASE_DIR, 'predictor', 'model.pkl')
        encoders_path = os.path.join(settings.BASE_DIR, 'predictor', 'encoders.pkl')
        self.assertTrue(os.path.exists(model_path), "model.pkl must exist for the test to run. Run train_model.py first.")
        self.assertTrue(os.path.exists(encoders_path), "encoders.pkl must exist for the test to run. Run train_model.py first.")

        # Valid input data for a low-risk borrower
        form_data = {
            'name': 'John Doe',
            'person_age': 30,
            'person_income': 100000,
            'person_home_ownership': 'OWN',
            'person_emp_length': 5.0,
            'loan_intent': 'EDUCATION',
            'loan_grade': 'A',
            'loan_amnt': 5000,
            'loan_int_rate': 6.5,
            'loan_percent_income': 5.0,
            'cb_person_default_on_file': 'N',
            'cb_person_cred_hist_length': 4.0,
        }

        # Submit form
        response = self.client.post(reverse('predictor:home'), data=form_data)
        
        # Verify it redirects to result page
        self.assertEqual(response.status_code, 302)
        
        # Verify a record was created in the database
        self.assertEqual(RiskAssessment.objects.count(), 1)
        assessment = RiskAssessment.objects.first()
        self.assertEqual(assessment.name, 'John Doe')
        self.assertIn(assessment.predicted_risk, ['LOW', 'MEDIUM', 'HIGH'])
        self.assertTrue(0.0 <= assessment.default_probability <= 100.0)
        self.assertIsNotNone(assessment.advice_text)

        # Follow redirect and verify result page
        result_url = reverse('predictor:result', kwargs={'pk': assessment.pk})
        self.assertEqual(response.url, result_url)
        
        result_response = self.client.get(result_url)
        self.assertEqual(result_response.status_code, 200)
        self.assertTemplateUsed(result_response, 'result.html')
        self.assertContains(result_response, 'John Doe')
        self.assertContains(result_response, 'Default Probability')
        self.assertContains(result_response, 'data:image/png;base64,')

    def test_history_page(self):
        """Verify the history page displays previously created assessments."""
        # Create a test assessment in DB
        RiskAssessment.objects.create(
            name='Jane Smith',
            age=25,
            income=80000,
            home_ownership='RENT',
            emp_length=2.0,
            loan_intent='MEDICAL',
            loan_grade='B',
            loan_amnt=15000,
            loan_int_rate=10.5,
            loan_percent_income=18.75,
            cb_person_default_on_file='Y',
            cb_person_cred_hist_length=3.0,
            predicted_risk='MEDIUM',
            default_probability=52.4,
            advice_text='Sample advice'
        )

        response = self.client.get(reverse('predictor:history'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'history.html')
        self.assertContains(response, 'Jane Smith')
        self.assertContains(response, 'MEDIUM RISK')
        self.assertContains(response, '52.4%')
