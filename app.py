import streamlit as st
import PyPDF2

st.title("LabSaarthi - AI Lab Manual Assistant")

uploaded_file = st.file_uploader("Upload Lab Manual PDF", type="pdf")

if uploaded_file is not None:
    pdf_reader = PyPDF2.PdfReader(uploaded_file)
    text = ""

    for page in pdf_reader.pages:
        text += page.extract_text()

    st.subheader("Extracted Text from Lab Manual:")
    st.write(text[:3000])  # show first 3000 characters