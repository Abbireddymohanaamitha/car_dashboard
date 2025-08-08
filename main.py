# ✅ Install dependencies:
# pip install streamlit pandas matplotlib ollama

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import ollama

# 🔄 Chat history for Ollama
convo = []

def stream_response(prompt):
    convo.append({'role': 'user', 'content': prompt})
    response = ''
    stream = ollama.chat(model='llama3.2', messages=convo, stream=True)
    for chunk in stream:
        response += chunk['message']['content']
    convo.append({'role': 'assistant', 'content': response})
    return response

# 🌟 Streamlit UI setup
st.set_page_config(page_title="Car Modification Advisor", page_icon="🚗")
st.title("🚗 Car Modification Advisor")
st.markdown("Get personalized car upgrade suggestions based on your vehicle, usage, and budget.")

# 📥 Collect user inputs
st.header("🔧 Enter Car Details")
brand = st.text_input("Car Brand", value="Honda")
model = st.text_input("Model", value="Civic")
year = st.number_input("Year of Manufacture", min_value=1990, max_value=2025, value=2014)
usage = st.selectbox("Usage Purpose", options=["Racing", "Off-road", "Daily Drive", "Show-car"])
budget = st.slider("Estimated Budget (₹)", min_value=10000, max_value=500000, value=100000, step=10000)
priority = st.selectbox("Main Priority", options=["Performance", "Aesthetics", "Comfort", "Balanced"])
mods = st.multiselect("Interested Modifications", options=[
    "Engine Tuning", "Exhaust Upgrade", "Suspension", "Body Kit", "Lighting", "Interior Decor", "Infotainment"
])

# 📊 Generate suggestions
if st.button("Suggest Upgrades"):
    # Compile car profile
    car_profile = {
        "Brand": brand,
        "Model": model,
        "Year": year,
        "Purpose": usage,
        "Budget": f"₹{budget}",
        "Priority": priority,
        "Modifications": mods if mods else ["General Suggestions"]
    }

    # Display car profile in table
    st.subheader("🚘 Your Car Profile")
    df = pd.DataFrame.from_dict(car_profile, orient='index', columns=['Details'])
    st.dataframe(df)

    # 📝 Build LLM prompt
    if mods:
        mod_text = f"I'm interested in modifications like: {', '.join(mods)}."
    else:
        mod_text = "I'm open to general upgrade suggestions."

    prompt = (
        f"Suggest car modifications for a {year} {brand} {model} intended for {usage} use. "
        f"The budget is ₹{budget} and priority is {priority}. {mod_text}"
    )

    # 💬 Get response from LLaMA via Ollama
    with st.spinner("Generating recommendations..."):
        response = stream_response(prompt)

    # 🔍 Show suggestions
    st.subheader("🔧 Modification Suggestions")
    st.write(response)

    # 💰 Budget visualization
    if mods:
        mod_summary = pd.DataFrame({
            'Category': mods,
            'Budget Share (₹)': [budget // len(mods) for _ in mods]
        })

        st.subheader("💸 Budget Allocation")
        fig, ax = plt.subplots()
        ax.pie(mod_summary["Budget Share (₹)"], labels=mod_summary["Category"], autopct='₹%1.0f')
        st.pyplot(fig)