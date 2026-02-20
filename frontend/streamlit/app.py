"""
Streamlit frontend for Personalized Healthcare AI Recommender.
"""

import os
import sys
from typing import Dict, List, Optional, Tuple
import requests

import httpx
import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.core.config import settings


class HealthcareFrontend:
    """Streamlit frontend for healthcare recommendations."""

    def __init__(self):
        self.api_base_url = os.getenv("API_BASE_URL", settings.api_url).rstrip("/")
        self.client = httpx.Client(timeout=30.0)

    def check_api_health(self) -> bool:
        """Check if API is healthy."""
        try:
            response = self.client.get(f"{self.api_base_url}/health")
            return response.status_code == 200
        except Exception:
            return False

    def create_patient(self, patient_data: Dict) -> Tuple[bool, Optional[Dict], Optional[str]]:
        """Create a new patient via API."""
        try:
            response = self.client.post(
                f"{self.api_base_url}/patients",
                json=patient_data,
                headers={"Content-Type": "application/json"},
            )
            if response.status_code == 200:
                return True, response.json(), None
            return False, None, f"HTTP {response.status_code}: {response.text}"
        except Exception as e:
            return False, None, str(e)

    def generate_recommendation(self, patient_id: str) -> Tuple[bool, Optional[Dict], Optional[str]]:
        """Generate recommendation for patient."""
        try:
            response = self.client.post(
                f"{self.api_base_url}/patients/{patient_id}/recommendations"
            )
            if response.status_code == 200:
                return True, response.json(), None
            return False, None, f"HTTP {response.status_code}: {response.text}"
        except Exception as e:
            return False, None, str(e)

    def get_explanation(self, patient_id: str) -> Tuple[bool, Optional[Dict], Optional[str]]:
        """Get prediction explanation."""
        try:
            response = self.client.get(f"{self.api_base_url}/patients/{patient_id}/explanation")
            if response.status_code == 200:
                return True, response.json(), None
            return False, None, f"HTTP {response.status_code}: {response.text}"
        except Exception as e:
            return False, None, str(e)

    def get_treatments(self) -> Tuple[bool, List[Dict], Optional[str]]:
        """Get all available treatments."""
        try:
            response = self.client.get(f"{self.api_base_url}/treatments")
            if response.status_code == 200:
                return True, response.json(), None
            return False, [], f"HTTP {response.status_code}: {response.text}"
        except Exception as e:
            return False, [], str(e)


def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="Personalized Healthcare AI Recommender",
        page_icon="🏥",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Custom CSS for better styling
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .tab-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2ca02c;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .sidebar-header {
        font-size: 1.2rem;
        font-weight: bold;
        color: #ff7f0e;
    }
    </style>
    """, unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.markdown('<h3 class="sidebar-header">🩺 Patient Summary</h3>', unsafe_allow_html=True)
        if "patient_data" in st.session_state:
            patient = st.session_state.patient_data
            st.write(f"**Name:** {patient['name']}")
            st.write(f"**Age:** {patient['age']}")
            st.write(f"**Gender:** {patient['gender']}")
            st.write(f"**Symptoms:** {', '.join(patient['current_symptoms'][:3])}")
            if len(patient['current_symptoms']) > 3:
                st.write(f"... and {len(patient['current_symptoms']) - 3} more")
            if patient.get('uploaded_reports'):
                st.write(f"**Reports:** {len(patient['uploaded_reports'])} file(s) uploaded")
            if "recommendation" in st.session_state:
                rec = st.session_state.recommendation
                st.metric("Risk Score", f"{rec['risk_score']:.2f}")
        else:
            st.info("No patient data yet. Create a profile in the Patient Input tab.")

    st.markdown('<h1 class="main-header">🏥 Personalized Healthcare AI Recommender</h1>', unsafe_allow_html=True)
    st.markdown("AI-powered treatment recommendations based on patient data")

    # Initialize frontend
    frontend = HealthcareFrontend()

    # Check API health
    with st.spinner("Checking API connection..."):
        api_healthy = frontend.check_api_health()
    if not api_healthy:
        st.error("🚫 API service is not available. Please ensure the backend is running.")
        st.stop()

    st.success("✅ Connected to backend successfully!")

    # Create tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📝 Patient Input", "📊 Risk Dashboard", "💊 Treatment Comparison", "🤖 Medical Chatbot"])

    with tab1:
        render_patient_input_tab(frontend)

    with tab2:
        render_risk_dashboard_tab(frontend)

    with tab3:
        render_treatment_comparison_tab(frontend)

    with tab4:
        render_medical_chatbot_tab(frontend)


def render_patient_input_tab(frontend: HealthcareFrontend):
    """Render patient input form."""
    st.markdown('<h2 class="tab-header">Patient Information Input</h2>', unsafe_allow_html=True)

    with st.form("patient_form"):
        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("Full Name", placeholder="Enter patient's full name")
            age = st.number_input("Age", min_value=0, max_value=150, value=30)
            gender = st.selectbox("Gender", ["male", "female", "other"])

        with col2:
            symptoms = st.multiselect(
                "Current Symptoms",
                [
                    "fever", "cough", "fatigue", "headache", "nausea", "chest pain",
                    "shortness of breath", "dizziness", "abdominal pain", "joint pain",
                    "sore throat", "loss of taste/smell", "rash", "vomiting", "diarrhea"
                ],
                default=[],
            )
            additional_symptoms = st.text_input(
                "Additional Symptoms (comma-separated)",
                placeholder="e.g., insomnia, back pain, anxiety"
            )

            risk_factors = st.multiselect(
                "Risk Factors",
                [
                    "smoking", "diabetes", "hypertension", "obesity", "family_history",
                    "sedentary_lifestyle", "high_cholesterol", "heart_disease", "asthma",
                    "kidney_disease", "liver_disease", "cancer_history"
                ],
                default=[],
            )
            additional_risk_factors = st.text_input(
                "Additional Risk Factors (comma-separated)",
                placeholder="e.g., stress, poor diet, recent surgery"
            )

        # Vital signs
        st.subheader("📏 Vital Signs")

        has_devices = st.checkbox(
            "🩺 I have medical devices at home (BP monitor, pulse oximeter)",
            value=False,
            help="Check this if you have a blood pressure monitor and/or pulse oximeter. "
                 "Otherwise we'll estimate values from simple questions."
        )

        col3, col4 = st.columns(2)

        with col3:
            heart_rate = st.number_input(
                "Heart Rate (bpm) — count pulse for 60 seconds",
                min_value=40, max_value=200, value=70,
                help="Place two fingers on your wrist or neck and count beats for 60 seconds."
            )
            temperature = st.number_input(
                "Temperature (°C)",
                min_value=35.0, max_value=45.0, value=36.6, step=0.1,
                help="Use any basic thermometer."
            )

        if has_devices:
            # ------- Exact numeric inputs (for users with devices) -------
            with col4:
                blood_pressure_systolic = st.slider(
                    "Blood Pressure Systolic", min_value=80, max_value=250, value=120
                )
                blood_pressure_diastolic = st.slider(
                    "Blood Pressure Diastolic", min_value=50, max_value=150, value=80
                )

            col5a, col5b = st.columns(2)
            with col5a:
                oxygen_saturation = st.slider(
                    "Oxygen Saturation (%)", min_value=70, max_value=100, value=98
                )
            with col5b:
                respiratory_rate = st.number_input(
                    "Respiratory Rate (breaths/min)", min_value=8, max_value=40, value=16
                )
        else:
            # ------- Simplified symptom-question mode -------
            with col4:
                st.info("💡 Answer these simple questions — we'll estimate your vital signs.")

            q_col1, q_col2 = st.columns(2)

            with q_col1:
                has_high_bp = st.radio(
                    "Have you been diagnosed with high blood pressure?",
                    ["No", "Yes", "Not sure"], index=0, horizontal=True,
                )
                feels_dizzy = st.radio(
                    "Do you feel dizzy when standing up quickly?",
                    ["No", "Yes"], index=0, horizontal=True,
                )

            with q_col2:
                feels_breathless = st.radio(
                    "Do you feel breathless during light activities (walking, climbing stairs)?",
                    ["No", "Yes"], index=0, horizontal=True,
                )
                lips_blue = st.radio(
                    "Do your lips or fingertips appear bluish?",
                    ["No", "Yes"], index=0, horizontal=True,
                )

            breathing_fast = st.radio(
                "Are you breathing noticeably faster than normal?",
                ["No", "Yes"], index=0, horizontal=True,
            )

            # ----- Estimate vital signs from answers -----
            # Blood pressure
            if has_high_bp == "Yes":
                blood_pressure_systolic = 145
                blood_pressure_diastolic = 95
            elif feels_dizzy == "Yes":
                blood_pressure_systolic = 100
                blood_pressure_diastolic = 65
            else:
                blood_pressure_systolic = 120
                blood_pressure_diastolic = 80

            # Oxygen saturation
            if lips_blue == "Yes":
                oxygen_saturation = 88
            elif feels_breathless == "Yes":
                oxygen_saturation = 93
            else:
                oxygen_saturation = 98

            # Respiratory rate
            if breathing_fast == "Yes" and feels_breathless == "Yes":
                respiratory_rate = 26
            elif breathing_fast == "Yes":
                respiratory_rate = 22
            elif feels_breathless == "Yes":
                respiratory_rate = 20
            else:
                respiratory_rate = 16

            # Show estimated values
            st.markdown("**Estimated Vital Signs:**")
            est_col1, est_col2, est_col3 = st.columns(3)
            est_col1.metric("Blood Pressure", f"{blood_pressure_systolic}/{blood_pressure_diastolic}")
            est_col2.metric("Oxygen Saturation", f"{oxygen_saturation}%")
            est_col3.metric("Respiratory Rate", f"{respiratory_rate}/min")

        # Lab results
        st.subheader("🧪 Lab Results (Optional)")
        col6, col7 = st.columns(2)

        with col6:
            glucose = st.number_input(
                "Blood Glucose (mg/dL)", min_value=50, max_value=500, value=100
            )
            cholesterol = st.number_input(
                "Total Cholesterol (mg/dL)", min_value=100, max_value=400, value=200
            )

        with col7:
            hemoglobin = st.number_input(
                "Hemoglobin (g/dL)", min_value=5.0, max_value=20.0, value=14.0, step=0.1
            )
            creatinine = st.number_input(
                "Creatinine (mg/dL)", min_value=0.1, max_value=10.0, value=1.0, step=0.1
            )

        # Test Reports Upload
        st.subheader("📄 Test Reports & Documents")
        uploaded_files = st.file_uploader(
            "Upload test reports, lab results, or medical documents",
            type=["pdf", "jpg", "jpeg", "png", "doc", "docx"],
            accept_multiple_files=True,
            help="Supported formats: PDF, Images (JPG/PNG), Word documents. Max 10MB per file."
        )

        if uploaded_files:
            # Basic validation
            oversized_files = [f.name for f in uploaded_files if f.size > 10 * 1024 * 1024]  # 10MB
            if oversized_files:
                st.error(f"❌ The following files exceed 10MB limit: {', '.join(oversized_files)}")
            else:
                st.success(f"✅ {len(uploaded_files)} file(s) uploaded successfully!")
                for file in uploaded_files:
                    st.write(f"📎 {file.name} ({file.size / 1024:.1f} KB, {file.type})")
                st.info("💡 Files will be processed with the patient data. Full file storage requires backend integration.")

        submitted = st.form_submit_button("🚀 Generate Recommendation", use_container_width=True)

        if submitted:
            # Process symptoms and risk factors first
            all_symptoms = symptoms.copy()
            if additional_symptoms.strip():
                extra_symptoms = [s.strip() for s in additional_symptoms.split(',') if s.strip()]
                all_symptoms.extend(extra_symptoms)

            all_risk_factors = risk_factors.copy()
            if additional_risk_factors.strip():
                extra_risks = [r.strip() for r in additional_risk_factors.split(',') if r.strip()]
                all_risk_factors.extend(extra_risks)

            # Validation
            errors = []
            if not name.strip():
                errors.append("Please enter patient's name")
            if age < 1 or age > 150:
                errors.append("Please enter a valid age (1-150)")
            if not all_symptoms:
                errors.append("Please select or enter at least one symptom")
            if heart_rate < 40 or heart_rate > 200:
                errors.append("Heart rate must be between 40-200 bpm")
            if temperature < 35.0 or temperature > 45.0:
                errors.append("Temperature must be between 35-45°C")

            # Check uploaded files
            valid_files = []
            if uploaded_files:
                for file in uploaded_files:
                    if file.size > 10 * 1024 * 1024:  # 10MB
                        errors.append(f"File '{file.name}' exceeds 10MB limit")
                    else:
                        valid_files.append(file)

            if errors:
                for error in errors:
                    st.error(f"❌ {error}")
                return

            # Prepare patient data
            patient_data = {
                "name": name.strip(),
                "age": age,
                "gender": gender,
                "medical_history": [],  # Could be expanded
                "current_symptoms": all_symptoms,
                "vital_signs": {
                    "heart_rate": heart_rate,
                    "blood_pressure_systolic": blood_pressure_systolic,
                    "blood_pressure_diastolic": blood_pressure_diastolic,
                    "temperature": temperature,
                    "oxygen_saturation": oxygen_saturation,
                    "respiratory_rate": respiratory_rate,
                },
                "lab_results": {
                    "glucose": glucose,
                    "cholesterol": cholesterol,
                    "hemoglobin": hemoglobin,
                    "creatinine": creatinine,
                },
                "risk_factors": all_risk_factors,
                "uploaded_reports": [
                    {
                        "filename": file.name,
                        "size": file.size,
                        "type": file.type
                    } for file in valid_files
                ] if valid_files else [],
            }

            # Note: In a production system, uploaded files would be stored securely
            # and their paths/IDs would be sent to the backend instead of metadata

            with st.spinner("🩺 Creating patient profile..."):
                success, patient, error = frontend.create_patient(patient_data)

            if success and patient:
                st.success(f"✅ Patient profile created for {patient['name']}")

                # Store patient ID in session state
                st.session_state.patient_id = patient["id"]
                st.session_state.patient_data = patient_data

                # Generate recommendation
                with st.spinner("🤖 Generating AI recommendation..."):
                    rec_success, recommendation, rec_error = frontend.generate_recommendation(patient["id"])

                if rec_success and recommendation:
                    st.session_state.recommendation = recommendation
                    display_recommendation(recommendation)
                else:
                    st.error(f"❌ Failed to generate recommendation: {rec_error}")
            else:
                st.error(f"❌ Failed to create patient profile: {error}")


def display_recommendation(recommendation: Dict):
    """Display recommendation results."""
    st.success("🎯 AI Recommendation Generated Successfully!")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("📋 Clinical Reasoning")
        st.write(recommendation["clinical_reasoning"])

    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.subheader("📊 Risk Assessment")
        st.metric("Risk Score", f"{recommendation['risk_score']:.2f}")
        st.metric("Confidence", f"{recommendation['confidence_score']:.1%}")
        st.metric("Causal Effect", f"{recommendation['causal_effect_estimate']:.3f}")
        st.markdown('</div>', unsafe_allow_html=True)

    # Alternative treatments
    if recommendation.get("alternative_treatments"):
        st.subheader("🔄 Alternative Treatment Options")
        for i, alt in enumerate(recommendation["alternative_treatments"][:3], 1):
            with st.expander(f"💊 Option {i}: {alt['name']}"):
                st.write(f"**Comparison:** {alt['comparison']}")
                st.write(f"**Pros:** {alt['pros']}")
                st.write(f"**Cons:** {alt['cons']}")
                st.progress(alt.get('effectiveness', 0.5), text="Effectiveness")


def render_risk_dashboard_tab(frontend: HealthcareFrontend):
    """Render risk dashboard."""
    st.markdown('<h2 class="tab-header">Risk Assessment Dashboard</h2>', unsafe_allow_html=True)

    if "patient_id" not in st.session_state:
        st.info("ℹ️ Please create a patient profile first in the Patient Input tab.")
        return

    patient_id = st.session_state.patient_id

    # Get explanation
    with st.spinner("🔍 Analyzing risk factors..."):
        success, explanation, error = frontend.get_explanation(patient_id)

    if success and explanation and "feature_importance" in explanation:
        st.subheader("🔍 Feature Importance Analysis")

        # Convert to dataframe for plotting
        features_df = pd.DataFrame(
            list(explanation["feature_importance"].items()), columns=["Feature", "Importance"]
        )
        features_df = features_df.sort_values("Importance", key=abs, ascending=False)

        # Plot feature importance
        fig = px.bar(
            features_df.head(10),
            x="Importance",
            y="Feature",
            orientation="h",
            title="Top 10 Risk Factors",
            color="Importance",
            color_continuous_scale="RdYlGn_r",
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

        # Risk factors interpretation
        st.subheader("📋 Risk Factor Interpretation")
        high_risk = features_df[features_df["Importance"] > 0.1]
        low_risk = features_df[features_df["Importance"] < -0.1]

        if len(high_risk) > 0:
            st.warning("⚠️ High-risk factors identified:")
            for _, row in high_risk.iterrows():
                st.write(f"• **{row['Feature']}**: {row['Importance']:.3f}")

        if len(low_risk) > 0:
            st.info("ℹ️ Protective factors:")
            for _, row in low_risk.iterrows():
                st.write(f"• **{row['Feature']}**: {row['Importance']:.3f}")
    else:
        st.error(f"❌ Risk analysis not available: {error or 'Please generate a recommendation first.'}")


def render_treatment_comparison_tab(frontend: HealthcareFrontend):
    """Render treatment comparison."""
    st.markdown('<h2 class="tab-header">Treatment Comparison Analysis</h2>', unsafe_allow_html=True)

    # Get all treatments
    with st.spinner("💊 Loading treatments..."):
        success, treatments, error = frontend.get_treatments()

    if not success or not treatments:
        st.error(f"❌ No treatments available: {error}")
        return

    # Convert to dataframe
    treatments_df = pd.DataFrame(treatments)

    # Search and filter
    col1, col2 = st.columns([2, 1])
    with col1:
        search_term = st.text_input("🔍 Search treatments", placeholder="Enter treatment name...")
    with col2:
        sort_by = st.selectbox("Sort by", ["effectiveness_score", "name", "category"], index=0)

    # Filter and sort
    filtered_df = treatments_df
    if search_term:
        filtered_df = treatments_df[
            treatments_df["name"].str.contains(search_term, case=False, na=False) |
            treatments_df["description"].str.contains(search_term, case=False, na=False)
        ]

    filtered_df = filtered_df.sort_values(sort_by, ascending=False)

    # Treatment comparison chart
    st.subheader("📈 Treatment Effectiveness Comparison")

    if len(filtered_df) > 0:
        fig = px.scatter(
            filtered_df,
            x="effectiveness_score",
            y="category",
            size="effectiveness_score",
            color="category",
            hover_data=["name", "description"],
            title=f"Treatment Effectiveness by Category ({len(filtered_df)} treatments)",
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

        # Treatment details
        st.subheader("💡 Treatment Details")
        selected_category = st.selectbox(
            "Select Category",
            options=sorted(filtered_df["category"].unique()),
            key="category_select"
        )

        category_treatments = filtered_df[filtered_df["category"] == selected_category]

        if len(category_treatments) == 0:
            st.info("No treatments found in this category.")
        else:
            for _, treatment in category_treatments.iterrows():
                with st.expander(f"💊 {treatment['name']} (Score: {treatment['effectiveness_score']:.2f})"):
                    col_a, col_b = st.columns(2)
                    with col_a:
                        st.write(f"**Description:** {treatment['description']}")
                        st.write(f"**Effectiveness:** {treatment['effectiveness_score']:.2f}")
                        st.progress(treatment['effectiveness_score'], text="Effectiveness")
                    with col_b:
                        st.write(f"**Side Effects:** {', '.join(treatment['side_effects'])}")
                        st.write(f"**Contraindications:** {', '.join(treatment['contraindications'])}")
    else:
        st.info("No treatments match your search criteria.")


def render_medical_chatbot_tab(frontend: HealthcareFrontend):
    """Simple medical chatbot UI that sends messages to backend chatbot endpoint."""
    st.markdown('<h2 class="tab-header">Medical Chatbot</h2>', unsafe_allow_html=True)

    st.markdown("Interact with the medical chatbot. The chatbot is intended to provide informational, medical-only guidance. It is not a substitute for professional medical advice.")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Display chat history
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f"**You:** {msg['text']}")
        else:
            st.markdown(f"**Bot:** {msg['text']}")

    user_input = st.text_input("Type your message to the medical assistant", key="chat_input")
    if st.button("Send", key="chat_send") and user_input.strip():
        # Append user message
        st.session_state.chat_history.append({"role": "user", "text": user_input.strip()})

        # Send to backend chatbot endpoint
        try:
            resp = frontend.client.post(
                f"{frontend.api_base_url}/chatbot",
                json={"message": user_input.strip()},
                headers={"Content-Type": "application/json"},
                timeout=30,
            )
            if resp.status_code == 200:
                bot_text = resp.json().get("reply", "Sorry, I couldn't process that.")
            else:
                bot_text = f"Error from chatbot service: HTTP {resp.status_code}"
        except Exception as e:
            bot_text = f"Chatbot request failed: {str(e)}"

        st.session_state.chat_history.append({"role": "bot", "text": bot_text})


if __name__ == "__main__":
    main()
