import streamlit as st
from chef_agent import generate_meal_plan, generate_shopping_list, format_shopping_list_as_text

# 1. Interface Configuration
st.set_page_config(page_title="Family Meal Bot", page_icon="🍛", layout="wide")

st.title("🍛 Smart Family Meal Planner")
st.markdown("""
**Zero-Braincell Planning:** Enter your family details, get a nutrition-balanced 
Indian meal plan, and export your shopping list for WhatsApp.
*(Strictly No Mango | No Daliya)*
""")

# 2. Sidebar for Settings
with st.sidebar:
    st.header("⚙️ Plan Settings")
    diet = st.selectbox("Dietary Preference", ["Vegetarian", "Non-Vegetarian"])
    days = st.select_slider("Number of Days", options=[3, 7, 14], value=7)
    calories = st.number_input("Target Daily Calories (Avg)", 1200, 4000, 2000)
    pantry_input = st.text_area("Pantry Items (Optional)", 
                               placeholder="e.g., Rice, Atta, Moong Dal, Oil, Salt",
                               help="Items listed here will be removed from your shopping list.")

# 3. Main Family Input
family_info = st.text_area(
    "👨‍👩‍👧‍👦 Who are we cooking for?", 
    placeholder="Example: 2 Adults (38), 1 Child (5 years), 1 Baby (10 months)",
    help="Gemini uses these ages to adjust spice levels and nutrients (e.g., softer food for babies)."
)

# Initialize Session State to keep data visible between button clicks
if 'current_plan' not in st.session_state:
    st.session_state.current_plan = None
if 'pantry_list' not in st.session_state:
    st.session_state.pantry_list = []

# 4. Action: Generate Meal Plan
if st.button("🚀 GENERATE MY FAMILY PLAN", use_container_width=True):
    if not family_info:
        st.error("Please enter family details (ages) first!")
    else:
        with st.spinner("Chef Gemini is analyzing nutrition and building your plan..."):
            try:
                # Prepare pantry list
                st.session_state.pantry_list = [i.strip() for i in pantry_input.split(",") if i.strip()]
                
                # Generate and store the plan
                st.session_state.current_plan = generate_meal_plan(
                    diet, calories, st.session_state.pantry_list, family_info, days
                )
                st.success(f"Successfully generated a {days}-day healthy plan!")
            except Exception as e:
                st.error(f"An error occurred: {e}")

# 5. Display the Plan and Shopping List
if st.session_state.current_plan:
    
    # --- SECTION A: THE MEAL PLAN ---
    st.divider()
    for day_data in st.session_state.current_plan.meal_plan:
        with st.expander(f"📅 DAY {day_data.day}", expanded=True):
            cols = st.columns(3)
            meal_types = [('Breakfast', 'breakfast', '🍳'), ('Lunch', 'lunch', '🍲'), ('Dinner', 'dinner', '🥘')]
            
            for label, key, emoji in meal_types:
                m = getattr(day_data, key)
                with cols[meal_types.index((label, key, emoji))]:
                    st.markdown(f"### {emoji} {label}")
                    st.subheader(m.dish_name)
                    st.caption(f"💡 {m.nutrition_focus}")
                    st.write(f"**Ingredients:** {', '.join(m.ingredients)}")

    # --- SECTION B: THE SHOPPING LIST ---
    st.divider()
    st.header("🛒 Market Preparation")
    
    if st.button("📝 GENERATE SHOPPING LIST FOR THESE MEALS", use_container_width=True):
        with st.spinner("Filtering ingredients against your pantry..."):
            try:
                shop_list = generate_shopping_list(st.session_state.current_plan, st.session_state.pantry_list)
                
                # Format for WhatsApp Export
                plain_text_list = format_shopping_list_as_text(shop_list)
                
                # Export Button
                st.download_button(
                    label="📲 SAVE LIST AS TEXT (For WhatsApp/Notes)",
                    data=plain_text_list,
                    file_name="shopping_list.txt",
                    mime="text/plain",
                    use_container_width=True
                )
                
                # Visual Categorized Display
                st.info("Items you already have in your pantry have been excluded.")
                categories = sorted(list(set(item.category for item in shop_list.items)))
                
                shop_cols = st.columns(len(categories) if len(categories) > 0 else 1)
                for idx, cat in enumerate(categories):
                    with shop_cols[idx % len(shop_cols)]:
                        st.markdown(f"**{cat.upper()}**")
                        for i in shop_list.items:
                            if i.category == cat:
                                st.write(f"- {i.item}")
            except Exception as e:
                st.error(f"Shopping List Error: {e}")

st.caption("v1.2 | Powered by Gemini 2.5 Flash | NO MANGO | NO DALIYA")