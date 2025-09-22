import streamlit as st

# Title of the app
st.title("Hello Streamlit 👋")

# Header and subheader
st.header("This is a header")
st.subheader("This is a subheader")

# Text
st.write("Streamlit makes it easy to build interactive web apps in Python!")

# Input box
name = st.text_input("Enter your name:")

# Button
if st.button("Say Hello"):
    st.success(f"Hello, {name}! Welcome to Streamlit 🚀")

# Slider
age = st.slider("Select your age", 1, 100, 25)
st.write(f"Your age is: {age}")

# Checkbox
if st.checkbox("Show Image"):
    st.image("https://streamlit.io/images/brand/streamlit-logo-secondary-colormark-darktext.png", width=200)
