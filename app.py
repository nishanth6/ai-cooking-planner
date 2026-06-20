import streamlit as st
import os
import json
from google import genai
from google.genai import types

def generate_meal_plan(schedule: str, preferences: str, budget: str) -> dict:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is missing.")
    
    client = genai.Client()
    
    prompt = f"""
    You are an expert chef and meal planner. Based on the following inputs, generate a meal plan.
    User Schedule: {schedule}
    Preferences/Dietary Restrictions: {preferences}
    Budget: {budget}
    
    Please provide the output in JSON format with the following keys exactly:
    - "meal_plan": A string detailing the Breakfast, Lunch, and Dinner plan.
    - "grocery_list": A string listing the required groceries.
    - "substitutions": A string providing alternative ingredients.
    - "budget_logic": A string explaining how this fits the budget.
    """
    
    response = client.models.generate_content(
        model='gemini-3.5-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2
        )
    )
    
    try:
        return json.loads(response.text)
    except json.JSONDecodeError:
        return {"error": "Failed to parse JSON response."}

def main():
    st.set_page_config(page_title="Cooking To-Do List", layout="centered")
    st.title("🍳 Cooking To-Do List & Meal Planner")
    
    st.markdown("Enter your daily schedule, preferences, and budget to get a customized meal plan!")
    
    schedule = st.text_area("Your Daily Schedule", "E.g., Work from 9 to 5, gym at 6 PM.")
    preferences = st.text_input("Dietary Preferences / Restrictions", "E.g., Vegetarian, No nuts")
    budget = st.text_input("Budget", "E.g., $50 for the week")
    
    if st.button("Generate Meal Plan"):
        if not schedule or not budget:
            st.warning("Please fill in schedule and budget.")
            return
            
        with st.spinner("Generating your meal plan..."):
            try:
                result = generate_meal_plan(schedule, preferences, budget)
                if "error" in result:
                    st.error(result["error"])
                else:
                    st.header("1. Breakfast/Lunch/Dinner plan")
                    st.markdown(result.get("meal_plan", "N/A"))
                    
                    st.header("2. Grocery list")
                    st.markdown(result.get("grocery_list", "N/A"))
                    
                    st.header("3. Substitutions")
                    st.markdown(result.get("substitutions", "N/A"))
                    
                    st.header("4. Budget feasibility logic")
                    st.markdown(result.get("budget_logic", "N/A"))
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()
