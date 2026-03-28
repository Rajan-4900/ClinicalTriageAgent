import streamlit as st
import requests
import pandas as pd
from db import SessionLocal, TriageRecord

API_URL = "http://127.0.0.1:8000/triage"

st.set_page_config(page_title="Clinical Triage Agent", page_icon="🏥", layout="wide")

st.title("🏥 Clinical Triage Agent")

# Define our elegant tabs
tab1, tab2, tab3 = st.tabs(["🩺 Triage Intake", "📊 Analytics Dashboard", "🗄️ Database Viewer"])

with tab1:
    st.markdown("Enter patient vitals and symptoms below to receive an automated triage priority and department routing.")

    with st.form("triage_form"):
        st.header("Patient Information")
        name = st.text_input("Patient Name", placeholder="e.g. John Doe")
        
        col1, col2 = st.columns(2)
        
        with col1:
            age = st.number_input("Age", min_value=0, max_value=120, value=30, step=1)
            bp = st.number_input("Systolic Blood Pressure (BP)", min_value=0, max_value=300, value=120, step=1)
            heart_rate = st.number_input("Heart Rate (bpm)", min_value=0, max_value=300, value=80, step=1)
            
        with col2:
            spo2 = st.number_input("SpO2 (%)", min_value=0, max_value=100, value=98, step=1)
            pain = st.slider("Pain Level (0-10)", min_value=0, max_value=10, value=5, step=1)
            
        symptoms = st.text_area("Symptoms", placeholder="e.g., severe chest pain, mild fever, breathing problem...")
        
        submitted = st.form_submit_button("Submit for Triage", type="primary")

    if submitted:
        payload = {
            "name": name if name else "Unknown",
            "age": age,
            "symptoms": symptoms,
            "bp": bp,
            "spo2": spo2,
            "heart_rate": heart_rate,
            "pain": pain
        }
        
        try:
            with st.spinner("Analyzing patient data..."):
                response = requests.post(API_URL, json=payload)
                response.raise_for_status()
                
                result = response.json()
                priority = result.get("priority")
                department = result.get("department")
                
                st.success("Triage Analysis Complete!")
                
                st.markdown("### 📋 Triage Result")
                res_col1, res_col2 = st.columns(2)
                
                with res_col1:
                    if priority == 1:
                        st.error(f"**Priority:** {priority} (CRITICAL)")
                    elif priority == 2:
                        st.warning(f"**Priority:** {priority} (URGENT)")
                    else:
                        st.info(f"**Priority:** {priority} (STANDARD)")
                        
                with res_col2:
                    st.info(f"**Department:** {department}")
                    
        except requests.exceptions.ConnectionError:
            st.error("⚠️ Could not connect to the Triage API. Is the FastAPI server running at 127.0.0.1:8000?")
        except Exception as e:
            st.error(f"⚠️ An error occurred: {e}")

with tab2:
    st.header("Live Triage Analytics")
    
    # Read the data straight from SQLAlchemy
    db = SessionLocal()
    records = db.query(TriageRecord).all()
    db.close()
    
    if not records:
        st.info("No patient data available yet. Please submit a patient in the Intake tab to view real-time statistics!")
    else:
        # High-level KPIs
        st.metric(label="Total Patients Processed", value=len(records))
        
        st.divider()
        st.markdown("### Distribution Analysis")
        
        # Render Bar charts
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.markdown("**Priority Load (Severity)**")
            priorities = [r.priority for r in records]
            # Initialize 1-5 to keep the chart axis clean even if count is 0
            p_counts = {f"Priority {i}": priorities.count(i) for i in range(1, 6)}
            df_prio = pd.DataFrame(
                list(p_counts.values()), 
                index=list(p_counts.keys()), 
                columns=["Patients"]
            )
            st.bar_chart(df_prio, color="#ff4b4b")
            
        with col_chart2:
            st.markdown("**Routing Destinations (Departments)**")
            depts = [r.department for r in records]
            d_counts = {}
            for d in depts:
                d_counts[d] = d_counts.get(d, 0) + 1
            df_dept = pd.DataFrame(
                list(d_counts.values()), 
                index=list(d_counts.keys()), 
                columns=["Patients"]
            )
            st.bar_chart(df_dept, color="#4b8bff")

with tab3:
    st.header("🗄️ Patient Database Records (CRUD)")
    st.markdown("View, Update, or Delete triage data directly from your SQLite database.")
    
    db = SessionLocal()
    all_records = db.query(TriageRecord).all()
    
    if not all_records:
        st.info("No records found in the database. Submit a patient first!")
    else:
        # Convert SQLAlchemy objects to list of dicts for pandas
        data = []
        for r in all_records:
            data.append({
                "ID": r.id,
                "Name": r.name,
                "Age": r.age,
                "Priority": r.priority,
                "Department": r.department,
                "BP": r.bp,
                "HR": r.heart_rate,
                "SpO2": r.spo2,
                "Pain": r.pain,
                "Symptoms": r.symptoms
            })
            
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        st.divider()
        st.subheader("🛠️ Manage Records (Update & Delete)")
        
        available_ids = [r.id for r in all_records]
        col_upd, col_del = st.columns(2)
        
        with col_upd:
            st.markdown("#### Update Record")
            upd_id = st.selectbox("Select Patient ID to Update", available_ids, key="upd_id")
            new_name = st.text_input("Edit Name (Leave blank to skip)", placeholder="e.g. Jane Doe")
            new_priority = st.selectbox("Edit Priority", ["Leave Unchanged", 1, 2, 3, 4, 5])
            
            if st.button("Update Patient Document"):
                record_to_update = db.query(TriageRecord).filter(TriageRecord.id == upd_id).first()
                if record_to_update:
                    if new_name:
                        record_to_update.name = new_name
                    if new_priority != "Leave Unchanged":
                        record_to_update.priority = new_priority
                    db.commit()
                    st.success(f"Patient #{upd_id} successfully updated!")
                    st.rerun()

        with col_del:
            st.markdown("#### Delete Record")
            del_id = st.selectbox("Select Patient ID to Delete", available_ids, key="del_id")
            
            if st.button("Permanently Delete Patient", type="primary"):
                record_to_delete = db.query(TriageRecord).filter(TriageRecord.id == del_id).first()
                if record_to_delete:
                    db.delete(record_to_delete)
                    db.commit()
                    st.warning(f"Patient #{del_id} deleted successfully.")
                    st.rerun()
                    
    db.close()
