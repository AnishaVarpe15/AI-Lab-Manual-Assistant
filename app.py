import streamlit as st
import PyPDF2
import re

from dotenv import load_dotenv
import os
from groq import Groq
load_dotenv()
groq_api_key = os.getenv("GROQ_API_KEY")
st.write("API Key Loaded:", groq_api_key is not None)
client = Groq(api_key=groq_api_key)
if not groq_api_key:
    st.error("API key not found. Please check .env file.")
    st.stop()
def get_ai_answer(question, experiment_text):
    context = experiment_text[:3000]

    prompt = f"""
You are a helpful lab assistant.

Answer using ONLY the experiment content.

If answer is not present, say:
"Not available in the lab manual."

Context:
{context}

Question:
{question}
"""

    try:
        response = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content

    except:
        sentences = re.split(r'[.!?]', experiment_text)

        answers = []
        for s in sentences:
            if any(word in s.lower() for word in question.lower().split()):
                answers.append(s.strip())

        if answers:
            return "\n".join(answers[:5])
        else:
            return experiment_text[:500]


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

    return ""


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

    exp_numbers = re.findall(r'Experiment\s*(\d+)', text, re.IGNORECASE)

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

        start_match = re.search(rf'Experiment\s*{exp_num}', text, re.IGNORECASE)

        next_exp = int(exp_num) + 1
        end_match = re.search(rf'Experiment\s*{next_exp}', text, re.IGNORECASE)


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
                ["procedure", "method", "steps", "process", "working"],
                ["result", "observation", "conclusion", "output"]
            )
            # 🔥 FALLBACK: detect numbered steps if procedure not found
            if not procedure:
                lines = experiment_text.split("\n")
            
                step_lines = []
                for line in lines:
                    line = line.strip()
                    if re.match(r'^\d+[\.\)]', line):   # matches 1.  2) etc
                        step_lines.append(line)
            
                if step_lines:
                    procedure = "\n".join(step_lines[:10])  # take first 10 steps
            theory = extract_section(
                experiment_text,
                ["theory", "principle"],
                ["procedure", "method", "steps"]
            )

            result = extract_section(
                experiment_text,
                ["result", "output"],
                ["conclusion", "observation"]
            )

            conclusion = extract_section(
                experiment_text,
                ["conclusion"],
                ["precaution", "viva", "discussion"]
            )
            viva = extract_section(
                experiment_text,
                ["viva", "questions", "oral questions"],
                ["experiment", "result", "conclusion"]
            )
            #DEBUG (temporary)
            st.write("🔍 DEBUG TEXT BELOW:")
            st.write(experiment_text[:1000])

# -----------------------------------
# Display Procedure
# -----------------------------------

            st.header("📘 Experiment Details")

            if aim:
                st.subheader("🎯 Aim")
                st.write(aim)

            # THEORY
            if theory:
                st.subheader("📖 Theory")
                st.write(theory)
            # APPARATUS
            if apparatus:
                st.subheader("🧰 Apparatus")
                st.write(apparatus)

            # PROCEDURE
            if procedure:
                st.subheader("🧪 Procedure")
                st.write(procedure)
            else:
                st.warning("Procedure not found, showing detected steps instead.")
                st.write(procedure if procedure else experiment_text[:500])
            # RESULT
            if result:
                st.subheader("📊 Result")
                st.write(result)
                
            # CONCLUSION
            if conclusion:
                st.subheader("✅ Conclusion")
                st.write(conclusion)
            # 🎤 VIVA QUESTIONS
            if viva:
                st.subheader("🎤 Viva Questions")
                st.write(viva)
            elif not viva:
                 st.subheader("🎤 Viva Questions (AI Generated)")
                 viva_answer = get_ai_answer(
                    "Generate 5 short viva questions based on this experiment. Only questions, no answers.",
                     experiment_text
                )
                
                 st.write(viva_answer)
            if not theory:
                theory = experiment_text[:500]
# -----------------------------------
# 📄 Generate Notes Section
# -----------------------------------

            st.header("📄 Smart Notes Generator")
            
            if st.button("Generate Notes"):
            
                st.write("Generating notes for revision...")
            
                notes = get_ai_answer(
                    "Create short exam revision notes for this experiment. Include aim, theory, procedure, and result in concise bullet points.",
                    experiment_text
                )
            
                st.subheader("📝 Generated Notes")
                st.write(notes)
# -----------------------------------
# Question Section
# -----------------------------------

            st.header("Ask Question")

            question = st.text_input("Ask anything about this experiment")

            if question:

                st.write("Searching lab manual...")

                q = question.lower()


# AIM QUESTION

                if "aim" in q or "objective" in q:

                    if aim:

                        st.subheader("Aim")

                        st.write(aim)
                    # 🔥 SIMPLE THEORY EXPLANATION
                    elif "explain theory" in q or "simple theory" in q:
                    
                        st.write("Generating simplified explanation...")
                    
                        answer = get_ai_answer(
                            "Explain the theory of this experiment in very simple student-friendly language.",
                            experiment_text
                        )
                    
                        st.subheader("📖 Simple Theory")
                        st.write(answer)
                    
                    
                    # 🔥 SHORT STEPS
                    elif "short steps" in q or "steps in short" in q:
                    
                        st.write("Generating short steps...")
                    
                        answer = get_ai_answer(
                            "Give short and clear step-by-step procedure in bullet points.",
                            experiment_text
                        )

                        st.subheader("🧪 Short Steps")
                        st.write(answer)


                    # 🔥 SUMMARY
                    elif "summary" in q or "summarize" in q:
                    
                        st.write("Generating summary...")
                    
                        answer = get_ai_answer(
                            "Summarize this experiment in 5-6 simple points for revision.",
                            experiment_text
                        )

                        st.subheader("📌 Summary")
                        st.write(answer)
                    else:
                        st.write("Using AI to find answer...")
                        answer = get_ai_answer(question, experiment_text)

                        st.subheader("🤖 AI Answer")
                        st.write(answer)
                        
                        
                        
                    
# PROCEDURE QUESTION

                elif "procedure" in q or "steps" in q:

                    if procedure:

                        st.subheader("Procedure")

                        st.write(procedure)

                    else:

                        st.write("Using AI to find answer...")
                        answer = get_ai_answer(question, experiment_text)

                        st.subheader("🤖 AI Answer")
                        st.write(answer)                       
                        


# APPARATUS QUESTION

                elif "apparatus" in q or "equipment" in q:

                    if apparatus:

                        st.subheader("Apparatus")

                        st.write(apparatus)

                    else:

                        st.write("Generating answer...")
                        answer = get_ai_answer(question, experiment_text)

                        st.subheader("🤖 AI Answer")
                        st.write(answer)
                        
                       

# GENERAL QUESTION

                # GENERAL QUESTION (AI Powered)

                else:

                    st.write("Generating answer...")

                    answer = get_ai_answer(question, experiment_text)

                    st.subheader("🤖 AI Answer")
                    st.write(answer)
                    
 