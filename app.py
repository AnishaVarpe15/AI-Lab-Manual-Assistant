import streamlit as st
import PyPDF2
import re
from google import genai
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv("GEMINI _API_KEY")

client = genai.Client(api_key=api_key)


# -----------------------------------
# Page Setup
# -----------------------------------

st.set_page_config(page_title="LabSaarthi", layout="wide")

st.title("LabSaarthi – AI Lab Manual Assistant")

st.write(
"Upload your lab manual PDF and explore experiments. "
"The assistant extracts procedures and answers questions from the manual."
)

# -----------------------------------
# Section Extraction Function
# -----------------------------------

def extract_section(text, section_names, next_sections):

    pattern = r'(' + '|'.join(section_names) + r')\s*[:\-]?\s*'
    match = re.search(pattern, text, re.IGNORECASE)

    if match:

        start = match.end()

        next_pattern = r'(' + '|'.join(next_sections) + r')\s*[:\-]?'
        next_match = re.search(next_pattern, text[start:], re.IGNORECASE)

        if next_match:
            end = start + next_match.start()
            return text[start:end].strip()

        else:
            return text[start:start+700].strip()

    return None


# -----------------------------------
# Upload PDF
# -----------------------------------

st.header("Upload Lab Manual PDF")

uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")

if uploaded_file:

    pdf_reader = PyPDF2.PdfReader(uploaded_file)

    text = ""

    for page in pdf_reader.pages:

        page_text = page.extract_text()

        if page_text:
            text += page_text


    # Preview
    st.subheader("Text Preview")
    st.write(text[:2000])


# -----------------------------------
# Detect Experiments
# -----------------------------------

    exp_numbers = re.findall(r'\n\s*(\d{1,2})\.\s', text)

    exp_numbers = sorted(list(set(exp_numbers)), key=int)

    experiments = [f"Experiment {i}" for i in exp_numbers]


    if experiments:

        col1, col2 = st.columns(2)

        with col1:

            st.header("Experiments Found")

            for exp in experiments:
                st.write("•", exp)

        with col2:

            st.header("Select Experiment")

            selected_exp = st.selectbox(
                "Choose Experiment",
                experiments
            )


# -----------------------------------
# Extract Selected Experiment
# -----------------------------------

        exp_num = re.search(r'\d+', selected_exp).group()

        start_match = re.search(rf'\n\s*{exp_num}\.\s', text)

        next_exp = int(exp_num) + 1
        end_match = re.search(rf'\n\s*{next_exp}\.\s', text)


        if start_match:

            start = start_match.start()

            if end_match:
                end = end_match.start()
                experiment_text = text[start:end]

            else:
                experiment_text = text[start:]


# -----------------------------------
# Extract Sections
# -----------------------------------

            aim = extract_section(
                experiment_text,
                ["aim", "objective"],
                ["apparatus", "materials", "procedure", "method"]
            )

            apparatus = extract_section(
                experiment_text,
                ["apparatus", "materials", "equipment"],
                ["procedure", "method", "steps"]
            )

            procedure = extract_section(
                experiment_text,
                ["procedure", "method", "steps"],
                ["result", "observation", "conclusion"]
            )


# -----------------------------------
# Display Procedure
# -----------------------------------

            st.header("Procedure")

            if procedure:

                st.write(procedure)

            else:

                st.warning(
                    "Procedure not clearly detected. Showing experiment content."
                )

                st.write(experiment_text[:2000])


# -----------------------------------
# Question Section
# -----------------------------------

            st.header("Ask Question")

            question = st.text_input(
                "Ask anything about this experiment"
            )

            if question:

                st.write("Searching lab manual...")

                q = question.lower()


# AIM QUESTION

                if "aim" in q or "objective" in q:

                    if aim:

                        st.subheader("Aim")

                        st.write(aim)

                    else:
                        st.write("Using AI to find answer...")

                        try:
                            response = client.models.generate_content(
                                model="gemini-2.0-flash",
                                contents=f"""
                                You are a helpful lab assistant.

                                Answer based on this experiment:
                                {experiment_text}

                                Question: {question}
                                """
                            )

                            st.subheader("AI Answer")
                            st.write(response.text)
                        except Exception as e:
                            st.warning("AI not available right now. Showing best possible answer from manual.")

                            sentences = re.split(r'[.!?]', experiment_text)

                            answers = []
                            for s in sentences:
                                if any(word in s.lower() for word in question.lower().split()):
                                    answers.append(s.strip())

                            if answers:
                                for a in answers[:5]:
                                    st.write(a)
                            else:
                                st.write(experiment_text[:500])
                        
                        
                    
# PROCEDURE QUESTION

                elif "procedure" in q or "steps" in q:

                    if procedure:

                        st.subheader("Procedure")

                        st.write(procedure)

                    else:

                        st.write("Using AI to find answer...")
                        try:
                            response = client.models.generate_content(
                                model="gemini-2.0-flash",
                                contents=f"""
                                You are a helpful lab assistant.

                                Answer based on this experiment:
                                {experiment_text}

                                Question: {question}
                                """
                            )

                            st.subheader("AI Answer")
                            st.write(response.text)
                        except Exception as e:
                            st.warning("AI not available right now. Showing best possible answer from manual.")

                            sentences = re.split(r'[.!?]', experiment_text)

                            answers = []
                            for s in sentences:
                                if any(word in s.lower() for word in question.lower().split()):
                                    answers.append(s.strip())

                            if answers:
                                for a in answers[:5]:
                                    st.write(a)
                            else:
                                st.write(experiment_text[:500])
                        


# APPARATUS QUESTION

                elif "apparatus" in q or "equipment" in q:

                    if apparatus:

                        st.subheader("Apparatus")

                        st.write(apparatus)

                    else:

                        st.write("Generating answer...")

                        try:
                            response = client.models.generate_content(
                                model="gemini-2.0-flash",
                                contents=f"""
                                You are a helpful lab assistant.

                                Answer based on this experiment:
                                {experiment_text}

                                Question: {question}
                                """
                            )

                            st.subheader("AI Answer")
                            st.write(response.text)
                        except Exception as e:
                            st.warning("AI not available right now. Showing best possible answer from manual.")

                            sentences = re.split(r'[.!?]', experiment_text)

                            answers = []
                            for s in sentences:
                                if any(word in s.lower() for word in question.lower().split()):
                                    answers.append(s.strip())

                            if answers:
                                for a in answers[:5]:
                                    st.write(a)
                            else:
                                st.write(experiment_text[:500])
                       

# GENERAL QUESTION

                # GENERAL QUESTION (AI Powered)

                else:

                    st.write("Generating answer...")

                    try:
                        response = client.models.generate_content(
                            model="gemini-2.0-flash",
                            contents=f"""
                            You are a helpful lab assistant.
                            Answer based on this experiment:
                            {experiment_text}

                            Question: {question}
                            """
                        )

                        st.subheader("AI Answer")
                        st.write(response.text)
                    except Exception as e:
                        st.warning("AI not available right now. Showing best possible answer from manual.")

                        sentences = re.split(r'[.!?]', experiment_text)

                        answers = []
                        for s in sentences:
                            if any(word in s.lower() for word in question.lower().split()):
                                answers.append(s.strip())

                        if answers:
                            for a in answers[:5]:
                                st.write(a)
                        else:
                            st.write(experiment_text[:500])
                    
 