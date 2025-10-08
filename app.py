import streamlit as st

# --- KNOWLEDGE BASE (CORPUS) ---
# All our treatment information is stored here in a simple text variable.
TREATMENT_CORPUS = """
General Migraine Treatment and Lifestyle Recommendations:

Pain Relievers:
For mild migraines, over-the-counter pain relievers can be effective. These include Ibuprofen (Advil, Motrin), Aspirin, and Acetaminophen (Tylenol). Taking them at the first sign of a migraine is most effective. Be careful with caffeine-containing medications, as overuse can lead to more headaches.

Triptans:
For moderate to severe pain, doctors often prescribe triptans. These drugs, like Sumatriptan and Rizatriptan, are very effective at stopping a migraine. They come as pills, nasal sprays, or injections. They are not suitable for people at risk of stroke or heart attack.

Preventive Medications:
If you have frequent or severe migraines, your doctor might suggest daily medication to prevent them. These can include blood pressure drugs (like propranolol), certain antidepressants, or anti-seizure medications. The goal is to reduce how often you get migraines and how bad they are.

Lifestyle and Home Remedies:
- Rest in a quiet, dark room: During a migraine attack, light and sound can make the pain worse. Resting in a dark, quiet space can provide significant relief.
- Use a cold compress: Placing a cold pack or a cool cloth on your forehead or the back of your neck can have a numbing effect and may dull the pain.
- Stay hydrated: Dehydration is a common migraine trigger. Make sure to drink plenty of water throughout the day.
- Manage stress: Stress is a major trigger for many people. Try relaxation techniques like deep breathing, meditation, or yoga.
- Maintain a regular sleep schedule: Go to bed and wake up around the same time every day, even on weekends. Lack of sleep or too much sleep can trigger migraines.
- Eat regular meals: Skipping meals can cause your blood sugar to drop, which can trigger a migraine.
- Identify and avoid triggers: Keep a diary to track your headaches. Note what you ate, your stress levels, and activities before the migraine started. This can help you find your personal triggers, which could be certain foods like aged cheese or processed meats, strong smells, or bright lights.
"""

# --- RULE-BASED EXPERT SYSTEM ---
def diagnose_migraine_from_rules(symptoms):
    """
    A simple rule-based system with 30 rules to diagnose migraine type.
    """
    score = {
        "Migraine without Aura": 0,
        "Migraine with Aura": 0,
        "Chronic Migraine": 0,
        "Vestibular Migraine": 0,
        "Menstrual Migraine": 0
    }

    # Rules 1-5 for Migraine without Aura
    if symptoms['headache']: score["Migraine without Aura"] += 1
    if symptoms['throbbing_pain']: score["Migraine without Aura"] += 1
    if symptoms['sensitivity_to_light']: score["Migraine without Aura"] += 1
    if symptoms['sensitivity_to_sound']: score["Migraine without Aura"] += 1
    if symptoms['nausea'] or symptoms['vomiting']: score["Migraine without Aura"] += 1

    # Rules 6-10 for Migraine with Aura
    if symptoms['visual_aura']: score["Migraine with Aura"] += 2 # Strong indicator
    if symptoms['sensory_aura']: score["Migraine with Aura"] += 2 # Strong indicator
    if symptoms['headache_follows_aura']: score["Migraine with Aura"] += 1
    if symptoms['headache'] and symptoms['visual_aura']: score["Migraine with Aura"] += 1
    if symptoms['headache'] and symptoms['sensory_aura']: score["Migraine with Aura"] += 1

    # Rules 11-15 for Chronic Migraine
    if symptoms['headache_frequency'] == '15+ days/month': score["Chronic Migraine"] += 5 # Very strong indicator

    # Rules 16-20 for Vestibular Migraine
    if symptoms['vertigo']: score["Vestibular Migraine"] += 2 # Strong indicator
    if symptoms['balance_problems']: score["Vestibular Migraine"] += 2 # Strong indicator
    if symptoms['vertigo'] and symptoms['headache']: score["Vestibular Migraine"] += 1

    # Rules 21-25 for Menstrual Migraine
    if symptoms['headache_with_menstruation']: score["Menstrual Migraine"] += 5 # Very strong indicator

    # Rules 26-30 - General qualifying rules that apply to most types
    base_score = 0
    if symptoms['worsens_with_activity']: base_score += 1
    if symptoms['family_history']: base_score += 1
    if symptoms['long_duration_headache']: base_score += 1
    if symptoms['throbbing_pain']: base_score += 1
    if symptoms['headache']: base_score += 1

    for migraine_type in score:
        score[migraine_type] += base_score

    # Determine the final diagnosis based on the highest score
    if all(value == base_score for value in score.values()):
        return "Not enough symptoms for a specific diagnosis.", 0

    diagnosis = max(score, key=score.get)
    confidence = (score[diagnosis] / 10) * 100  # Simple confidence calculation
    return diagnosis, min(100, confidence)


# --- RECOMMENDATION SYSTEM (Simplified RAG) ---
def get_recommendations(symptoms):
    """
    Finds keywords from symptoms and retrieves relevant paragraphs from the corpus.
    """
    keywords = {
        'pain': ['headache', 'throbbing_pain'],
        'preventive': ['headache_frequency'],
        'lifestyle': ['family_history', 'worsens_with_activity'],
        'triptans': ['headache', 'throbbing_pain']
    }
    
    triggered_keywords = set()
    for key, symptom_list in keywords.items():
        for symptom in symptom_list:
            # Handle special case for frequency
            if symptom == 'headache_frequency' and symptoms[symptom] == '15+ days/month':
                triggered_keywords.add(key)
            elif symptom != 'headache_frequency' and symptoms[symptom]:
                triggered_keywords.add(key)

    recommendations = ""
    if 'pain' in triggered_keywords or 'triptans' in triggered_keywords:
        recommendations += "\n\n" + "\n".join([line for line in TREATMENT_CORPUS.split('\n') if "Pain Relievers:" in line or "Triptans:" in line or "For mild migraines" in line or "For moderate to severe pain" in line])

    if 'preventive' in triggered_keywords:
        recommendations += "\n\n" + "\n".join([line for line in TREATMENT_CORPUS.split('\n') if "Preventive Medications:" in line or "If you have frequent" in line])
        
    if 'lifestyle' in triggered_keywords or not recommendations: # Show lifestyle by default
         recommendations += "\n\n" + "\n".join([line for line in TREATMENT_CORPUS.split('\n') if "Lifestyle and Home Remedies:" in line or "Rest in a quiet" in line or "Use a cold compress" in line or "Stay hydrated" in line or "Manage stress" in line or "Maintain a regular sleep schedule" in line or "Eat regular meals" in line or "Identify and avoid triggers" in line])

    return recommendations if recommendations else "No specific recommendations generated. Please see general advice."


# --- STREAMLIT USER INTERFACE ---
st.set_page_config(page_title="Simple Migraine Diagnosis", layout="centered")

st.title("Simple Expert System for Migraine Diagnosis")

st.write("""
This is a simplified expert system to help identify a potential migraine type based on your symptoms.
**Please check the boxes that apply to you.**
""")

st.header("Symptom Checklist")

symptoms = {}

# Column layout for a cleaner look
col1, col2 = st.columns(2)

with col1:
    st.subheader("Primary Symptoms")
    symptoms['headache'] = st.checkbox("One-sided headache")
    symptoms['throbbing_pain'] = st.checkbox("Throbbing or pulsating pain")
    symptoms['sensitivity_to_light'] = st.checkbox("Sensitivity to light")
    symptoms['sensitivity_to_sound'] = st.checkbox("Sensitivity to sound")
    symptoms['nausea'] = st.checkbox("Nausea")
    symptoms['vomiting'] = st.checkbox("Vomiting")
    symptoms['long_duration_headache'] = st.checkbox("Headaches last 4+ hours")
    symptoms['worsens_with_activity'] = st.checkbox("Pain worsens with activity")

with col2:
    st.subheader("Aura & Triggers")
    symptoms['visual_aura'] = st.checkbox("Visual disturbances (flashing lights, blind spots)")
    symptoms['sensory_aura'] = st.checkbox("Sensory issues (tingling, numbness)")
    symptoms['headache_follows_aura'] = st.checkbox("Headache follows these disturbances")
    symptoms['vertigo'] = st.checkbox("Vertigo or dizziness")
    symptoms['balance_problems'] = st.checkbox("Problems with balance")
    symptoms['headache_with_menstruation'] = st.checkbox("Headaches linked to menstrual cycle")
    symptoms['family_history'] = st.checkbox("Family history of migraines")

# A separate section for frequency
st.subheader("Frequency")
symptoms['headache_frequency'] = st.radio(
    "How often do you get headaches?",
    ('Fewer than 15 days/month', '15+ days/month'),
    horizontal=True
)

st.divider()

if st.button("Analyze My Symptoms", type="primary"):
    if not any(symptoms.values()):
        st.warning("Please select at least one symptom.")
    else:
        # 1. Get diagnosis from the rule-based system
        diagnosis, confidence = diagnose_migraine_from_rules(symptoms)

        st.subheader("Rule-Based Diagnosis")
        st.write(f"**Potential Diagnosis:** {diagnosis}")
        st.write(f"**Confidence:** {int(confidence)}%")
        st.progress(int(confidence))

        # 2. Get recommendations from the simple retriever
        recommendations = get_recommendations(symptoms)

        st.subheader("AI Recommendations from Knowledge Base")
        st.info(recommendations)
        
        st.warning("**Disclaimer:** This tool is for informational purposes only and is not a substitute for professional medical advice. Always consult a doctor.", icon="⚠️")