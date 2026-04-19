import pdfplumber
import google.generativeai as genai
import os
import json
import pandas as pd
import streamlit as st


def extract_text_from_pdf(uploaded_file):
    """Try to extract selectable text from a text-based PDF using pdfplumber."""
    text = ""
    try:
        with pdfplumber.open(uploaded_file) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
        return text
    except Exception as e:
        st.error(f"Error reading PDF: {e}")
        return ""


def process_pdf_with_gemini_vision(uploaded_file):
    """
    Send the PDF directly to Gemini using the File API.
    This works for BOTH text-based and scanned/image-based PDFs.
    Gemini's vision model can read the raw bytes of the PDF natively.
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        st.error("GEMINI_API_KEY is missing from your .env file.")
        return None

    try:
        genai.configure(api_key=api_key)

        # Reset file pointer to the beginning before reading
        uploaded_file.seek(0)
        pdf_bytes = uploaded_file.read()

        # Upload the PDF to Gemini File API
        st.info("Uploading PDF to Gemini vision engine...")
        import tempfile, pathlib

        # Write bytes to a temp file so the SDK can upload it
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(pdf_bytes)
            tmp_path = tmp.name

        sample_file = genai.upload_file(
            path=tmp_path,
            display_name=uploaded_file.name,
            mime_type="application/pdf"
        )

        # Clean up temp file
        pathlib.Path(tmp_path).unlink(missing_ok=True)

        model = genai.GenerativeModel("gemini-2.5-flash")

        prompt = """
        You are an expert data extraction algorithm.
        I will provide you with a PDF document (which may be scanned or image-based).
        Your task is to identify ALL structured entities, tabular data, forms, or key-value pairs within the document and convert them strictly into a JSON array of flat objects.
        Each object in the array represents a single distinct record or row of data.
        If the document is a single entity (like an invoice or form), extract its fields into one object within the array.
        If there are multiple items or rows in tables, extract them as multiple objects in the array.
        Use consistent and descriptive keys.
        Return ONLY valid JSON. Do not include markdown formatting like ```json ... ```.
        Start with [ and end with ].
        """

        response = model.generate_content([prompt, sample_file])

        # Clean the response of any accidental markdown fences
        json_string = response.text.strip()
        if json_string.startswith("```json"):
            json_string = json_string[7:]
        if json_string.startswith("```"):
            json_string = json_string[3:]
        if json_string.endswith("```"):
            json_string = json_string[:-3]

        data = json.loads(json_string.strip())
        df = pd.DataFrame(data)
        return df

    except Exception as e:
        st.error(f"Error during Gemini Vision extraction: {e}")
        return None


def process_pdf_with_gemini(text):
    """Process extracted text through Gemini for structured JSON output (text-based PDFs)."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        st.error("API Key is not working well.")
        return None

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')

        prompt = """
        You are an expert data extraction algorithm. 
        I will provide you with unstructured text extracted from a document.
        Your task is to identify structured entities, tabular data, forms, or key-value pairs within the text and convert it strictly into a JSON array of flat objects. 
        Each object in the array represents a single distinct record or row of data.
        If the document is a single entity (like an invoice), extract its fields into one object within the array.
        If there are multiple items, extract them as multiple objects in the array.
        Use consistent and descriptive keys.
        Return ONLY valid JSON. Do not include markdown formatting like ```json ... ```. 
        Start with [ and end with ].
        """

        response = model.generate_content([prompt, text])

        # Clean the response if it has markdown by accident
        json_string = response.text.strip()
        if json_string.startswith("```json"):
            json_string = json_string[7:]
        if json_string.startswith("```"):
            json_string = json_string[3:]
        if json_string.endswith("```"):
            json_string = json_string[:-3]

        data = json.loads(json_string.strip())
        df = pd.DataFrame(data)
        return df

    except Exception as e:
        st.error(f"Error during AI extraction: {e}")
        return None
