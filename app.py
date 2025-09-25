import streamlit as st
import re
import pdfplumber

# --- Helper Functions & Data ---

# A comprehensive list of common English "stop words"
# This list is similar to the one used in the JavaScript version.
STOP_WORDS = {
  'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your', 'yours', 
  'yourself', 'yourselves', 'he', 'him', 'his', 'himself', 'she', 'her', 'hers', 'herself', 
  'it', 'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which', 
  'who', 'whom', 'this', 'that', 'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be', 
  'been', 'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing', 'a', 'an', 
  'the', 'and', 'but', 'if', 'or', 'because', 'as', 'until', 'while', 'of', 'at', 'by', 
  'for', 'with', 'about', 'against', 'between', 'into', 'through', 'during', 'before', 
  'after', 'above', 'below', 'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off', 'over', 
  'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why', 
  'how', 'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 
  'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 's', 't', 'can', 
  'will', 'just', 'don', 'should', 'now', 'd', 'll', 'm', 'o', 're', 've', 'y', 'ain', 
  'aren', 'couldn', 'didn', 'doesn', 'hadn', 'hasn', 'haven', 'isn', 'ma', 'mightn', 
  'mustn', 'needn', 'shan', 'shouldn', 'wasn', 'weren', 'won', 'wouldn', 'experience', 
  'work', 'job', 'company', 'team', 'role', 'responsibilities', 'duties', 'skills', 
  'requirements', 'qualifications', 'education', 'etc'
}

def process_text(text):
    """
    Processes text by cleaning it, tokenizing, and removing stop words.
    :param text: The input text (resume or job description).
    :return: A set of unique, meaningful words.
    """
    if not text:
        return set()
    
    # 1. Convert to lowercase
    text = text.lower()
    # 2. Remove punctuation and numbers
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\d+', '', text)
    # 3. Split into words (tokenize) and remove stop words
    words = {word for word in text.split() if word not in STOP_WORDS and len(word) > 2}
    
    return words

def extract_text_from_pdf(uploaded_file):
    """Extracts text from an uploaded PDF file."""
    if uploaded_file is None:
        return ""
    try:
        with pdfplumber.open(uploaded_file) as pdf:
            full_text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    full_text += page_text + "\n"
        return full_text
    except Exception as e:
        st.error(f"Error reading PDF file: {e}")
        return ""

# --- Streamlit App UI ---

# Set page configuration
st.set_page_config(
    page_title="ATS Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

# --- App Header ---
st.title("ATS Resume Analyzer 📄")
st.markdown("""
<style>
    .stApp {
        background-color: #181818;
        color: #f5f5f5;
    }
    .main-header {
        font-size: 1.2rem;
        color: #f5f5f5; /* Light color for dark bg */
    }
    .resume-header {
        color: #4fc3f7;
        font-weight: bold;
        font-size: 1.3rem;
    }
    .jobdesc-header {
        color: #ffb74d;
        font-weight: bold;
        font-size: 1.3rem;
    }
    .modelresume-header {
        color: #81c784;
        font-weight: bold;
        font-size: 1.1rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        background-color: #212121; /* Dark button */
        color: #f5f5f5;
        font-weight: bold;
    }
    .results-card {
        background-color: #23272f;
        padding: 2rem;
        border-radius: 10px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.3);
        margin-bottom: 2rem;
    }
    .keywords-container {
        padding: 0.75rem;
        border-radius: 8px;
        line-height: 1.6;
        color: #f5f5f5;
    }
    .matched-keywords {
        background-color: #263238;
        color: #81c784;
    }
    .missing-keywords {
        background-color: #3e2723;
        color: #ffb74d;
    }
</style>
""", unsafe_allow_html=True)
st.markdown('<p class="main-header">Get an instant analysis of how well your resume matches a job description. Boost your chances of getting noticed!</p>', unsafe_allow_html=True)
st.markdown("---")


# --- Input Section ---
col1, col2 = st.columns(2)

with col1:
    st.header("Your Resume")
    resume_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"], key="resume_uploader")
    
    st.header("Model Resume (Optional)")
    model_resume_file = st.file_uploader("Upload a model resume (PDF)", type=["pdf"], key="model_resume_uploader")


with col2:
    st.header("Job Description")
    job_desc_text = st.text_area("Paste the job description here...", height=350, label_visibility="collapsed")

# --- Analysis Trigger ---
if st.button("Analyze My Resume"):
    if resume_file is not None and job_desc_text.strip():
        with st.spinner("Analyzing your documents..."):
            resume_text = extract_text_from_pdf(resume_file)
            
            if not resume_text:
                st.error("Could not extract text from your uploaded resume. The PDF might be empty or scanned as an image.")
            else:
                resume_keywords = process_text(resume_text)
                job_desc_keywords = process_text(job_desc_text)

                if not job_desc_keywords:
                    st.error("Could not extract any keywords from the job description. Please check the provided text.")
                else:
                    # --- Analysis Logic vs Job Description ---
                    jd_matched_keywords = resume_keywords.intersection(job_desc_keywords)
                    jd_missing_keywords = job_desc_keywords.difference(resume_keywords)
                    
                    jd_score = (len(jd_matched_keywords) / len(job_desc_keywords)) * 100 if job_desc_keywords else 0
                    
                    st.markdown("---")
                    st.header("Analysis vs. Job Description")
                    
                    # --- Results Display vs Job Description ---
                    with st.container():
                        st.markdown('<div class="results-card">', unsafe_allow_html=True)
                        
                        score_color = "#28a745" if jd_score >= 75 else "#ffc107" if jd_score >= 50 else "#dc3545"
                        st.markdown(f'<h3>Match Score: <span style="color:{score_color}; font-size: 2.5rem;">{jd_score:.1f}%</span></h3>', unsafe_allow_html=True)
                        st.progress(int(jd_score))
                        st.markdown(f"Your resume matched **{len(jd_matched_keywords)}** out of **{len(job_desc_keywords)}** crucial keywords from the job description.")
                        
                        st.markdown("<br>", unsafe_allow_html=True)
                        
                        res_col1, res_col2 = st.columns(2)
                        
                        with res_col1:
                            st.subheader(f"✅ Matched Keywords ({len(jd_matched_keywords)})")
                            if jd_matched_keywords:
                                st.markdown(f'<div class="keywords-container matched-keywords">{", ".join(sorted(list(jd_matched_keywords)))}</div>', unsafe_allow_html=True)
                            else:
                                st.info("No keywords matched.")

                        with res_col2:
                            st.subheader(f"❌ Missing Keywords ({len(jd_missing_keywords)})")
                            if jd_missing_keywords:
                                st.markdown(f'<div class="keywords-container missing-keywords">{", ".join(sorted(list(jd_missing_keywords)))}</div>', unsafe_allow_html=True)
                            else:
                                st.info("Great job! No critical keywords seem to be missing.")

                        st.markdown('</div>', unsafe_allow_html=True)

                    # --- Analysis Logic vs Model Resume ---
                    if model_resume_file is not None:
                        model_resume_text = extract_text_from_pdf(model_resume_file)
                        if model_resume_text:
                            model_keywords = process_text(model_resume_text)
                            if model_keywords:
                                model_matched_keywords = resume_keywords.intersection(model_keywords)
                                model_missing_keywords = model_keywords.difference(resume_keywords)
                                model_score = (len(model_matched_keywords) / len(model_keywords)) * 100
                                
                                st.header("Analysis vs. Model Resume")
                                with st.container():
                                    st.markdown('<div class="results-card">', unsafe_allow_html=True)
                                    
                                    score_color = "#28a745" if model_score >= 75 else "#ffc107" if model_score >= 50 else "#dc3545"
                                    st.markdown(f'<h3>Match Score: <span style="color:{score_color}; font-size: 2.5rem;">{model_score:.1f}%</span></h3>', unsafe_allow_html=True)
                                    st.progress(int(model_score))
                                    st.markdown(f"Your resume matched **{len(model_matched_keywords)}** out of **{len(model_keywords)}** keywords from the model resume.")
                                    
                                    st.markdown("<br>", unsafe_allow_html=True)
                                    
                                    res_col3, res_col4 = st.columns(2)
                                    
                                    with res_col3:
                                        st.subheader(f"✅ Keywords from Model Resume ({len(model_matched_keywords)})")
                                        if model_matched_keywords:
                                            st.markdown(f'<div class="keywords-container matched-keywords">{", ".join(sorted(list(model_matched_keywords)))}</div>', unsafe_allow_html=True)
                                        else:
                                            st.info("No keywords matched.")

                                    with res_col4:
                                        st.subheader(f"❌ Missing from Your Resume ({len(model_missing_keywords)})")
                                        if model_missing_keywords:
                                            st.markdown(f'<div class="keywords-container missing-keywords">{", ".join(sorted(list(model_missing_keywords)))}</div>', unsafe_allow_html=True)
                                        else:
                                            st.info("Great job! Your resume contains all keywords from the model.")

                                    st.markdown('</div>', unsafe_allow_html=True)

    else:
        st.warning("Please upload your resume (PDF) and paste the job description to get an analysis.")

