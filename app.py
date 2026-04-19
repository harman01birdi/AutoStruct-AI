import streamlit as st
import pandas as pd
import os
import io
import plotly.express as px
from dotenv import load_dotenv

# Load environment variables securely
load_dotenv()

# Setup page config
st.set_page_config(
    page_title="Data Structure & EDA Engine",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Dark Theme Custom CSS
st.markdown("""
<style>
    /* Global Background and Text */
    .stApp {
        background-color: #0d1117;
        color: #c9d1d9;
        font-family: 'Inter', sans-serif;
    }
    
    /* Headings */
    h1, h2, h3, h4, h5, h6 {
        color: #58a6ff;
        font-weight: 600;
    }
    
    /* File Uploader styling */
    .stFileUploader > div > div {
        background-color: rgba(22, 27, 34, 0.8) !important;
        border: 1px dashed #30363d !important;
        border-radius: 12px;
    }

    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        background-color: #0d1117;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px 4px 0 0;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
        color: #8b949e;
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        color: #58a6ff !important;
        border-bottom: 2px solid #58a6ff !important;
    }

    /* Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #1f6feb 0%, #388bfd 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px;
        padding: 0.5rem 1rem !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
        font-weight: bold;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(88, 166, 255, 0.4) !important;
    }

    /* Sidebar aesthetics */
    [data-testid="stSidebar"] {
        background-color: #161b22;
        border-right: 1px solid #30363d;
    }
    
    /* Dataframes mapping */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid #30363d;
    }
</style>
""", unsafe_allow_html=True)

st.title("📊 AI Auto-Struct & EDA Engine")
st.markdown("Upload **CSV**, **Excel**, or **PDF** files. We will structure the data and generate an automated Exploratory Data Analysis (EDA) report.")

# ----- SIDEBAR -----
with st.sidebar:
    st.header("⚙️ How it works")
    st.markdown("1. **Upload** your file below.")
    st.markdown("2. We **extract** and structure the data.")
    st.markdown("3. View the **EDA Insights**.")

# ----- MAIN CONTENT -----

uploaded_file = st.file_uploader("Drop your file here", type=["csv", "xlsx", "pdf"])

if uploaded_file is not None:
    file_extension = uploaded_file.name.split(".")[-1].lower()
    
    st.success(f"File **{uploaded_file.name}** uploaded successfully!")
    
    # We will use tabs to organize the workflow
    tab1, tab2, tab3 = st.tabs(["📄 Data Extraction", "📊 Automated EDA", "🤖 Ask the Data"])
    
    with tab1:
        st.subheader("Data Extraction & Structuring")
        # Placeholder for data logic
        df = None
        
        with st.spinner(f"Processing {file_extension.upper()} file..."):
            if file_extension == "csv":
                df = pd.read_csv(uploaded_file)
            elif file_extension == "xlsx":
                df = pd.read_excel(uploaded_file)
            elif file_extension == "pdf":
                st.info("PDF detected. Extracting text and routing through the AI Extraction Engine...")
                from extractor import extract_text_from_pdf, process_pdf_with_gemini, process_pdf_with_gemini_vision
                raw_text = extract_text_from_pdf(uploaded_file)
                if raw_text.strip():
                    # Text-based PDF: use extracted text
                    df = process_pdf_with_gemini(raw_text)
                else:
                    # Scanned / image-based PDF: send raw PDF to Gemini vision
                    st.warning("No selectable text found. Switching to Gemini Vision (OCR) mode for scanned PDFs...")
                    df = process_pdf_with_gemini_vision(uploaded_file)
            
        if df is not None:
            st.dataframe(df, use_container_width=True)
            st.success(f"Successfully loaded {df.shape[0]} rows and {df.shape[1]} columns.")
            
            # Allow user to download structured data
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Structured CSV",
                data=csv,
                file_name="structured_data.csv",
                mime="text/csv",
            )
            
    with tab2:
        st.subheader("Automated Exploratory Data Analysis")
        if df is not None:
            st.markdown("---")
            st.markdown("### 📈 Interactive Custom Charts")
            
            # Interactive Plotly UI
            col1, col2, col3 = st.columns(3)
            with col1:
                plot_type = st.selectbox("Select Chart Type", ["Bar Chart", "Scatter Plot", "Line Chart", "Pie Chart"])
            with col2:
                x_axis = st.selectbox("Category (X-Axis) / Labels", df.columns, index=0)
            with col3:
                y_axis = st.selectbox("Value (Y-Axis)", df.columns, index=min(1, len(df.columns)-1))
                
            fig = None
            try:
                if plot_type == "Bar Chart":
                    fig = px.bar(df, x=x_axis, y=y_axis, template="plotly_dark", color_discrete_sequence=['#58a6ff'])
                elif plot_type == "Scatter Plot":
                    fig = px.scatter(df, x=x_axis, y=y_axis, template="plotly_dark", color_discrete_sequence=['#ff7b72'])
                elif plot_type == "Line Chart":
                    fig = px.line(df, x=x_axis, y=y_axis, template="plotly_dark", color_discrete_sequence=['#3fb950'])
                elif plot_type == "Pie Chart":
                    fig = px.pie(df, names=x_axis, values=y_axis, template="plotly_dark")
            except Exception as e:
                st.warning(f"Could not render {plot_type}. Please select appropriate numeric/categorical columns. Error: {e}")
                
            if fig:
                # Add some premium UI polish to the chart layout
                fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)
                
            st.markdown("---")
            st.markdown("### 🤖 Full AI Profiling Report")
            with st.expander("Open Detailed Automated Report"):
                with st.spinner("Generating Detailed AI Profile (This takes a minute)..."):
                    from ydata_profiling import ProfileReport
                    from streamlit_pandas_profiling import st_profile_report
                    
                    profile = ProfileReport(df, title="Automated EDA Report", explorative=True)
                    st_profile_report(profile)
        else:
            st.warning("Please extract data first.")

    with tab3:
        st.subheader("🤖 Chat with your Data")
        if df is not None:
            st.info("Ask questions about your data")
            user_q = st.text_input("Enter your question about this dataset:")
            if user_q:
                with st.spinner("Analyzing..."):
                    import google.generativeai as genai
                    genai.configure(api_key=os.environ.get("GEMINI_API_KEY", ""))
                    try:
                        # Convert a sample of rows to markdown for context
                        context = df.head(50).to_markdown()
                        prompt = f"Here is a sample of the data (first 50 rows):\n{context}\n\nUser Question: {user_q}\nBased on this dataset, please provide an insight or answer."
                        model = genai.GenerativeModel('gemini-2.5-flash')
                        response = model.generate_content(prompt)
                        st.write(response.text)
                    except Exception as e:
                        st.error(f"Error querying AI: {e}. Please ensure you have set your Gemini API key.")
        else:
            st.warning("Please extract data first.")
