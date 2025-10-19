import streamlit as st
import requests
import json
import time
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="HD Screening Tool",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'responses' not in st.session_state:
    st.session_state.responses = {}
if 'current_question' not in st.session_state:
    st.session_state.current_question = 0
if 'language' not in st.session_state:
    st.session_state.language = 'en'
if 'translation_cache' not in st.session_state:
    st.session_state.translation_cache = {}

# Language options with codes (including South Indian languages)
LANGUAGES = {
    'English': 'en',
    'Hindi': 'hi',
    'Spanish': 'es',
    'French': 'fr',
    'German': 'de',
    'Italian': 'it',
    'Portuguese': 'pt',
    'Dutch': 'nl',
    'Russian': 'ru',
    'Chinese (Simplified)': 'zh-cn',
    'Japanese': 'ja',
    'Korean': 'ko',
    'Arabic': 'ar',
    # South Indian Languages
    'Tamil': 'ta',
    'Telugu': 'te', 
    'Kannada': 'kn',
    'Malayalam': 'ml',
    'Marathi': 'mr',
    'Bengali': 'bn',
    'Gujarati': 'gu',
    'Punjabi': 'pa',
    'Urdu': 'ur',
    'Odia': 'or'
}

# Questionnaire data
QUESTIONS = {
    'cognitive': [
        "Do you find it hard to concentrate or stay focused?",
        "Have you recently struggled with planning or organizing daily tasks?",
        "Do you easily forget familiar names or places?",
        "Have others noticed that you repeat questions or statements?",
        "Do you lose things or misplace objects more than usual?",
        "Do you find yourself making poor decisions more frequently?",
        "Do you have trouble following conversations or stories?",
        "Do you feel confused in familiar environments?"
    ],
    'psychiatric': [
        "Do you feel unusually irritable or angry?",
        "Have you experienced prolonged sadness or hopelessness?",
        "Have you lost interest in activities you previously enjoyed?",
        "Do you have difficulty sleeping, even when tired?",
        "Have you experienced sudden mood swings?",
        "Do you feel anxious or on edge most days?",
        "Do you have obsessive thoughts or repetitive behaviors?",
        "Have you had thoughts of self-harm or suicide?"
    ],
    'behavioral': [
        "Have you become more impulsive or reckless?",
        "Do you show less empathy or interest in others' feelings?",
        "Has your motivation significantly decreased without reason?",
        "Are people around you commenting that you have 'changed'?"
    ],
    'motor': [
        "Have you noticed involuntary jerking or twitching movements?",
        "Do you find it difficult to maintain your balance while walking?",
        "Have you been dropping things more often than usual?",
        "Do your hands or feet move when you're not trying to move them?",
        "Have you started slurring your speech?",
        "Do you feel stiffness or rigidity in your limbs?",
        "Have you experienced difficulty chewing or swallowing?",
        "Have you noticed facial grimacing without cause?"
    ],
    'family_general': [
        "Does anyone in your biological family have Huntington's disease?",
        "Have you noticed a gradual worsening of multiple symptoms over months or years?"
    ]
}

SCALE_OPTIONS = {
    0: "Never",
    1: "Rarely", 
    2: "Sometimes",
    3: "Often",
    4: "Always"
}

def translate_text(text, target_language='en'):
    """Translate text using multiple fallback methods"""
    if target_language == 'en' or not text:
        return text
    
    # Check cache first
    cache_key = f"{text}_{target_language}"
    if cache_key in st.session_state.translation_cache:
        return st.session_state.translation_cache[cache_key]
    
    # Try translation service
    try:
        translated = translate_with_mymemory(text, target_language)
        if translated and translated != text:
            st.session_state.translation_cache[cache_key] = translated
            return translated
    except Exception:
        pass
    
    # Fallback: Return original text
    return text

def translate_with_mymemory(text, target_language):
    """Use MyMemory Translation API (free)"""
    try:
        url = "https://api.mymemory.translated.net/get"
        params = {
            'q': text,
            'langpair': f'en|{target_language}',
            'de': 'hdscreening@example.com'
        }
        
        response = requests.get(url, params=params, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get('responseStatus') == 200:
                translated = data.get('responseData', {}).get('translatedText', '')
                if translated and translated.lower() != text.lower():
                    return translated
        
        return translate_with_libretranslate(text, target_language)
        
    except Exception:
        return translate_with_libretranslate(text, target_language)

def translate_with_libretranslate(text, target_language):
    """Use LibreTranslate API (free)"""
    try:
        url = "https://libretranslate.de/translate"
        data = {
            'q': text,
            'source': 'en',
            'target': target_language,
            'format': 'text'
        }
        
        response = requests.post(url, data=data, timeout=5)
        if response.status_code == 200:
            result = response.json()
            translated = result.get('translatedText', '')
            if translated and translated.lower() != text.lower():
                return translated
                
    except Exception:
        pass
    
    return basic_translation_fallback(text, target_language)

def basic_translation_fallback(text, target_language):
    """Enhanced translation for common medical terms including Indian languages"""
    translations = {
        'es': {
            'Never': 'Nunca', 'Rarely': 'Raramente', 'Sometimes': 'A veces',
            'Often': 'A menudo', 'Always': 'Siempre', 'Yes': 'Sí', 'No': 'No',
            'Score': 'Puntuación', 'Results': 'Resultados', 'Symptoms': 'Síntomas',
            'Cognitive': 'Cognitivo', 'Motor': 'Motor', 'Psychiatric': 'Psiquiátrico',
            'Behavioral': 'Conductual', 'Question': 'Pregunta', 'Answer': 'Respuesta',
            'Selected': 'Seleccionado'
        },
        'hi': {
            'Never': 'कभी नहीं', 'Rarely': 'शायद ही कभी', 'Sometimes': 'कभी कभी',
            'Often': 'अक्सर', 'Always': 'हमेशा', 'Yes': 'हाँ', 'No': 'नहीं',
            'Score': 'स्कोर', 'Results': 'परिणाम', 'Symptoms': 'लक्षण',
            'Cognitive': 'संज्ञानात्मक', 'Motor': 'मोटर', 'Psychiatric': 'मानसिक',
            'Behavioral': 'व्यवहारिक', 'Question': 'प्रश्न', 'Answer': 'उत्तर',
            'Selected': 'चयनित'
        },
        'ta': {
            'Never': 'ஒருபோதும் இல்லை', 'Rarely': 'அரிதாக', 'Sometimes': 'சில நேரங்களில்',
            'Often': 'அடிக்கடி', 'Always': 'எப்பொழுதும்', 'Yes': 'ஆம்', 'No': 'இல்லை',
            'Score': 'மதிப்பெண்', 'Results': 'முடிவுகள்', 'Symptoms': 'அறிகுறிகள்',
            'Cognitive': 'அறிவாற்றல்', 'Motor': 'இயக்க', 'Psychiatric': 'மனநல',
            'Behavioral': 'நடத்தை', 'Question': 'கேள்வி', 'Answer': 'பதில்',
            'Selected': 'தேர்ந்தெடுக்கப்பட்டது'
        },
        'te': {
            'Never': 'ఎప్పుడూ లేదు', 'Rarely': 'అరుదుగా', 'Sometimes': 'కొన్నిసార్లు',
            'Often': 'తరచుగా', 'Always': 'ఎల్లప్పుడూ', 'Yes': 'అవును', 'No': 'లేదు',
            'Score': 'స్కోర్', 'Results': 'ఫలితాలు', 'Symptoms': 'లక్షణాలు',
            'Cognitive': 'జ్ఞానపరమైన', 'Motor': 'మోటార్', 'Psychiatric': 'మానసిక',
            'Behavioral': 'ప్రవర్తనా', 'Question': 'ప్రశ్న', 'Answer': 'సమాధానం',
            'Selected': 'ఎంచుకోబడింది'
        },
        'kn': {
            'Never': 'ಎಂದಿಗೂ ಇಲ್ಲ', 'Rarely': 'ಅಪರೂಪವಾಗಿ', 'Sometimes': 'ಕೆಲವೊಮ್ಮೆ',
            'Often': 'ಆಗಾಗ್ಗೆ', 'Always': 'ಯಾವಾಗಲೂ', 'Yes': 'ಹೌದು', 'No': 'ಇಲ್ಲ',
            'Score': 'ಅಂಕ', 'Results': 'ಫಲಿತಾಂಶಗಳು', 'Symptoms': 'ಲಕ್ಷಣಗಳು',
            'Cognitive': 'ಅರಿವಿನ', 'Motor': 'ಮೋಟಾರ್', 'Psychiatric': 'ಮಾನಸಿಕ',
            'Behavioral': 'ವರ್ತನೆಯ', 'Question': 'ಪ್ರಶ್ನೆ', 'Answer': 'ಉತ್ತರ',
            'Selected': 'ಆಯ್ಕೆಮಾಡಲಾಗಿದೆ'
        },
        'ml': {
            'Never': 'ഒരിക്കലും ഇല്ല', 'Rarely': 'അപൂർവ്വമായി', 'Sometimes': 'ചിലപ്പോൾ',
            'Often': 'പലപ്പോഴും', 'Always': 'എല്ലായ്‌പ്പോഴും', 'Yes': 'അതെ', 'No': 'ഇല്ല',
            'Score': 'സ്കോർ', 'Results': 'ഫലങ്ങൾ', 'Symptoms': 'ലക്ഷണങ്ങൾ',
            'Cognitive': 'വൈജ്ഞാനിക', 'Motor': 'മോട്ടോർ', 'Psychiatric': 'മാനസിക',
            'Behavioral': 'പെരുമാറ്റം', 'Question': 'ചോദ്യം', 'Answer': 'ഉത്തരം',
            'Selected': 'തിരഞ്ഞെടുത്തു'
        }
    }
    
    if target_language in translations:
        lang_dict = translations[target_language]
        for eng_word, translated_word in lang_dict.items():
            text = text.replace(eng_word, translated_word)
    
    return text

def calculate_score():
    """Calculate total score and interpretation"""
    total_score = sum(st.session_state.responses.values())
    
    if total_score <= 20:
        level = "Unlikely"
        interpretation = "Unlikely to have HD; symptoms could be related to stress or unrelated conditions."
        color = "green"
    elif total_score <= 50:
        level = "Mild Concern"
        interpretation = "Mild concern; consult a doctor if symptoms persist or worsen."
        color = "yellow"
    elif total_score <= 80:
        level = "Moderate Concern"
        interpretation = "Moderate concern; consider neurological evaluation."
        color = "orange"
    else:
        level = "High Concern"
        interpretation = "High concern; strongly advised to consult a neurologist and consider genetic counseling."
        color = "red"
    
    return total_score, level, interpretation, color

def create_score_visualization():
    """Create score visualization"""
    total_score, level, interpretation, color = calculate_score()
    
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = total_score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "HD Screening Score"},
        delta = {'reference': 60},
        gauge = {
            'axis': {'range': [None, 120]},
            'bar': {'color': color},
            'steps': [
                {'range': [0, 20], 'color': "lightgreen"},
                {'range': [21, 50], 'color': "yellow"},
                {'range': [51, 80], 'color': "orange"},
                {'range': [81, 120], 'color': "red"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 80
            }
        }
    ))
    
    fig.update_layout(height=400)
    return fig, total_score, level, interpretation

def create_category_breakdown():
    """Create category breakdown chart"""
    categories = ['Cognitive', 'Psychiatric', 'Behavioral', 'Motor', 'Family/General']
    category_keys = ['cognitive', 'psychiatric', 'behavioral', 'motor', 'family_general']
    
    scores = []
    max_scores = []
    
    question_idx = 0
    for i, category in enumerate(category_keys):
        category_score = 0
        category_questions = len(QUESTIONS[category])
        
        for j in range(category_questions):
            if question_idx in st.session_state.responses:
                category_score += st.session_state.responses[question_idx]
            question_idx += 1
        
        scores.append(category_score)
        max_scores.append(category_questions * 4)
    
    percentages = [score/max_score * 100 if max_score > 0 else 0 for score, max_score in zip(scores, max_scores)]
    
    fig = px.bar(
        x=categories,
        y=percentages,
        title="Symptom Category Breakdown (%)",
        labels={'x': 'Categories', 'y': 'Percentage Score'},
        color=percentages,
        color_continuous_scale='RdYlGn_r'
    )
    
    fig.update_layout(height=400)
    return fig

# Sidebar
st.sidebar.header("🧠 HD Screening Tool")
st.sidebar.markdown("---")

# Language selection
selected_language = st.sidebar.selectbox(
    "🌐 Select Language",
    list(LANGUAGES.keys()),
    index=0
)
current_lang_code = LANGUAGES[selected_language]

if st.session_state.language != current_lang_code:
    st.session_state.language = current_lang_code
    st.session_state.translation_cache.clear()

if current_lang_code != 'en':
    st.sidebar.success(f"🌐 Translation: {selected_language}")
    if st.sidebar.button("🔄 Refresh Translations"):
        st.session_state.translation_cache.clear()
        st.rerun()
else:
    st.sidebar.info("🇺🇸 English (Original)")

# Translation help
with st.sidebar.expander("🌍 Language Support"):
    st.markdown("""
    **Supported Languages:**
    - **Indian Languages**: Hindi, Tamil, Telugu, Kannada, Malayalam, Marathi, Bengali, Gujarati, Punjabi, Urdu, Odia
    - **International**: English, Spanish, French, German, Italian, Portuguese, Dutch, Russian, Chinese, Japanese, Korean, Arabic
    
    **Translation Quality:**
    - ✅ Basic medical terms
    - ✅ Scale responses  
    - ✅ Interface elements
    - 🔄 Questions (via API)
    """)

# Progress
total_questions = sum(len(questions) for questions in QUESTIONS.values())
answered_questions = len(st.session_state.responses)
progress = answered_questions / total_questions if total_questions > 0 else 0

st.sidebar.markdown("### 📊 Progress")
st.sidebar.progress(progress)
st.sidebar.write(f"{answered_questions}/{total_questions} questions answered")

# Main content
st.title("🧠 Huntington's Disease Preliminary Screening Tool")

# Disclaimer
with st.expander("⚠️ Important Disclaimer - Please Read", expanded=True):
    disclaimer = """
    This tool is for informational purposes only and is **NOT a substitute for professional medical evaluation or genetic testing**.
    
    Huntington's disease requires:
    - Neurological assessment by a qualified healthcare provider
    - Genetic confirmation (HTT gene testing)
    - Comprehensive clinical evaluation
    
    If you score in the moderate or high concern range, please seek medical advice from a healthcare professional.
    
    **This screening tool cannot diagnose Huntington's disease.**
    """
    
    translated_disclaimer = translate_text(disclaimer, st.session_state.language)
    st.markdown(translated_disclaimer)

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📝 Questionnaire", "📊 Results", "ℹ️ About HD", "📋 Resources"])

with tab1:
    st.markdown("### Huntington's Disease Screening Questionnaire")
    st.markdown(f"**Scale:** 0=Never, 1=Rarely, 2=Sometimes, 3=Often, 4=Always")
    st.markdown("---")
    
    question_idx = 0
    
    for category, questions in QUESTIONS.items():
        category_title = category.replace('_', ' & ').title()
        st.markdown(f"### 🔹 {category_title} Symptoms")
        
        for i, question in enumerate(questions):
            translated_question = translate_text(question, st.session_state.language)
            
            st.markdown(f"**Question {question_idx + 1}:** {translated_question}")
            
            # Get current value
            current_value = st.session_state.responses.get(question_idx, 0)
            
            # Create radio button for response
            response = st.radio(
                f"Select your response for question {question_idx + 1}",
                options=list(SCALE_OPTIONS.keys()),
                format_func=lambda x: f"{x} - {translate_text(SCALE_OPTIONS[x], st.session_state.language)}",
                key=f"q_{question_idx}",
                index=current_value,
                horizontal=True,
                label_visibility="collapsed"
            )
            
            # Update response in session state
            st.session_state.responses[question_idx] = response
            
            # Show current selection
            selected_text = translate_text(SCALE_OPTIONS[response], st.session_state.language)
            st.caption(f"✓ {translate_text('Selected', st.session_state.language)}: {response} - {selected_text}")
            
            st.markdown("---")
            question_idx += 1
        
        st.markdown("")  # Add spacing between categories

with tab2:
    st.markdown("### 📊 Screening Results")
    
    if len(st.session_state.responses) == total_questions:
        # Score visualization
        fig, total_score, level, interpretation = create_score_visualization()
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown(f"### Score: {total_score}/120")
            st.markdown(f"### Level: {level}")
            st.markdown(f"**Interpretation:** {translate_text(interpretation, st.session_state.language)}")
            
            # Recommendations based on score
            if total_score <= 20:
                st.success("✅ Low risk indication")
                recommendation = "Continue monitoring your health and consult a healthcare provider if symptoms develop or worsen."
            elif total_score <= 50:
                st.warning("⚠️ Mild concern")
                recommendation = "Consider consulting with your primary care physician, especially if symptoms persist or interfere with daily activities."
            elif total_score <= 80:
                st.warning("🔶 Moderate concern")
                recommendation = "Recommend evaluation by a neurologist and discussion about genetic counseling."
            else:
                st.error("🚨 High concern")
                recommendation = "Strongly recommend urgent consultation with a neurologist and genetic counseling."
            
            st.markdown(f"**Recommendation:** {translate_text(recommendation, st.session_state.language)}")
        
        # Category breakdown
        st.markdown("### Symptom Category Analysis")
        category_fig = create_category_breakdown()
        st.plotly_chart(category_fig, use_container_width=True)
        
        # Export results
        if st.button("📄 Generate Report"):
            report_data = {
                'Date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'Total Score': total_score,
                'Risk Level': level,
                'Interpretation': interpretation,
                'Recommendation': recommendation
            }
            
            # Add individual responses
            q_idx = 0
            for cat, qs in QUESTIONS.items():
                for j, q in enumerate(qs):
                    report_data[f'Q{q_idx+1}'] = st.session_state.responses.get(q_idx, 0)
                    q_idx += 1
            
            df = pd.DataFrame([report_data])
            csv = df.to_csv(index=False)
            
            st.download_button(
                label="📥 Download Results (CSV)",
                data=csv,
                file_name=f"HD_Screening_Results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    else:
        st.info(f"Please complete all {total_questions} questions to see your results. ({answered_questions}/{total_questions} completed)")
        st.progress(progress)

with tab3:
    st.markdown("### ℹ️ About Huntington's Disease")
    
    hd_info = """
    **Huntington's Disease (HD)** is a progressive neurodegenerative disorder that affects movement, cognition, and emotions.
    
    #### Key Characteristics:
    - **Genetic Condition**: Caused by mutations in the HTT gene
    - **Progressive**: Symptoms worsen over time
    - **Hereditary**: 50% chance of inheritance from an affected parent
    - **Age of Onset**: Usually 30-50 years, but can vary
    
    #### Main Symptom Categories:
    1. **Motor Symptoms**: Involuntary movements (chorea), balance problems, difficulty with coordination
    2. **Cognitive Symptoms**: Problems with thinking, planning, memory, and concentration
    3. **Psychiatric Symptoms**: Depression, anxiety, irritability, mood changes
    
    #### Diagnosis:
    - Genetic testing for HTT gene mutation
    - Neurological examination
    - Imaging studies (MRI, PET scans)
    - Clinical assessment of symptoms
    
    #### Treatment:
    - No cure currently available
    - Medications to manage symptoms
    - Physical therapy and occupational therapy
    - Speech therapy
    - Psychological support and counseling
    """
    
    translated_info = translate_text(hd_info, st.session_state.language)
    st.markdown(translated_info)

with tab4:
    st.markdown("### 📋 Helpful Resources")
    
    resources = """
    #### Medical Resources:
    - **Huntington's Disease Society of America (HDSA)**: https://hdsa.org/
    - **European Huntington's Disease Network (EHDN)**: https://www.ehdn.org/
    - **Huntington's Disease Association (International / UK)**: https://www.hda.org.uk/

    #### Genetic Counseling & Support Organizations:
    - **National Society of Genetic Counselors (NSGC)**: https://www.nsgc.org/
    - **Genetic Alliance**: https://geneticalliance.org/
    - **Genetics Home Reference (NIH / now MedlinePlus Genetics)**: https://medlineplus.gov/genetics/

    #### Support & Education:
    - **HDBuzz (research news for HD)**: https://en.hdbuzz.net/

    #### Research and Clinical Trials:
    - **ClinicalTrials.gov**: https://clinicaltrials.gov/
    - **Huntington's Disease Clinical Research Congress**: https://huntingtonstudygroup.org/annual-meeting/2025-hd-clinical-research-congress/

    #### Emergency Contacts & Crisis Resources:
    - **Crisis Text Line (US)**: Text HOME to 741741
    - **US National Suicide & Crisis Lifeline**: https://988lifeline.org/ (call or text 988)
    - **International Association for Suicide Prevention - Crisis Centres Database**: https://www.iasp.info/resources/Crisis_Centres/
    """
    
    translated_resources = translate_text(resources, st.session_state.language)
    st.markdown(translated_resources)
    
    st.markdown("---")
    st.markdown("#### 🚨 When to Seek Immediate Help:")
    emergency_info = """
    Seek immediate medical attention if you experience:
    - Thoughts of self-harm or suicide
    - Severe depression or anxiety
    - Rapid worsening of symptoms
    - Difficulty swallowing or breathing
    - Severe balance problems leading to frequent falls
    """
    
    translated_emergency = translate_text(emergency_info, st.session_state.language)
    st.markdown(translated_emergency)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray; font-size: 0.8em;'>
    <p>⚠️ This tool is for educational purposes only. Always consult healthcare professionals for medical advice.</p>
    <p>🧠 Huntington's Disease Screening Tool | Powered by Streamlit</p>
</div>
""", unsafe_allow_html=True)