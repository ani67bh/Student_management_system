import streamlit as st
import pandas as pd
import numpy as np

# st.set_page_config() — MUST be the first Streamlit command
# Sets browser tab title and layout style
# layout="wide" → uses full browser width instead of centered narrow column
st.set_page_config(page_title="Streamlit Basics", layout="wide")

# st.title() — displays large heading at top of page (like HTML <h1>)
st.title("🤖 Streamlit Basics Demo")

# st.markdown() — renders markdown text (supports **bold**, _italic_, code, etc.)
st.markdown("This app demonstrates core Streamlit widgets and layouts.")

# ── Sidebar ───────────────────────────────────────────────
# st.sidebar creates a collapsible panel on the left side of the screen
# Everything inside "with st.sidebar:" appears in that left panel
with st.sidebar:
    # st.header() — displays medium-sized heading (like HTML <h2>)
    st.header("⚙️ Settings")
    
    # st.selectbox() — creates a dropdown menu
    # Returns the selected value (e.g., "gpt-4-turbo")
    # UI: Click to see options, select one → value stored in model_choice variable
    model_choice = st.selectbox("Select Model", ["claude-3-opus", "gpt-4-turbo", "claude-3-haiku"])
    
    # st.slider() — creates a draggable slider
    # Parameters: label, min_value, max_value, default_value, step
    # UI: Drag handle left/right to select a number between 0.0 and 2.0
    temperature = st.slider("Temperature", 0.0, 2.0, 0.7, step=0.1)
    
    # st.number_input() — creates a number input box with +/- buttons
    # Parameters: label, min, max, default
    # UI: Type a number or click +/- arrows to change value
    max_tokens = st.number_input("Max Tokens", 100, 4096, 1000)
    
    # st.divider() — adds a horizontal line separator (like HTML <hr>)
    st.divider()
    
    # st.markdown() with f-string — displays dynamic text using current variable values
    st.markdown(f"**Current Config:**\n- Model: `{model_choice}`\n- Temp: `{temperature}`")

# ── Main Content: Columns ─────────────────────────────────
# st.columns(3) — splits the page into 3 equal-width columns
# Returns a list of column objects [col1, col2, col3]
# UI: Three side-by-side sections, each taking 1/3 of the width
col1, col2, col3 = st.columns(3)

# "with col1:" means everything inside goes into the first column
with col1:
    # st.metric() — displays a KPI card with big number and change indicator
    # Parameters: label, value, delta (change from previous)
    # UI: Card showing "0.95" with green "↑ +0.02 vs last week" below
    st.metric("Accuracy", "0.95", delta="+0.02 vs last week")

with col2:
    # delta_color="inverse" → makes negative delta green (good) instead of red
    # Useful when "down is good" (e.g., lower latency, lower cost)
    # UI: Card showing "432ms" with green "↓ -18ms" (since negative latency is good)
    st.metric("Avg Latency", "432ms", delta="-18ms", delta_color="inverse")

with col3:
    # Positive delta → shows red "↑ +$0.51" (increase in cost is bad)
    st.metric("Total Cost", "$4.23", delta="+$0.51")

# ── Interactive Widgets ───────────────────────────────────
# st.subheader() — displays smaller heading (like HTML <h3>)
st.subheader("Try the Input Widgets")

# st.text_area() — creates multi-line text input box
# height=100 → sets box height in pixels
# UI: Large text box where user can type multiple lines (like a comment box)
user_text = st.text_area("Enter a prompt:", height=100)

# st.button() — creates a clickable button
# type="primary" → makes it blue/highlighted (instead of default gray)
# Returns True when clicked, False otherwise
# UI: Blue button with rocket emoji and "Process" text
if st.button("🚀 Process", type="primary"):
    # This code only runs when button is clicked
    if user_text:
        # st.spinner() — shows animated loading indicator while code runs
        # UI: Spinning wheel with "Processing..." text appears
        with st.spinner("Processing..."):
            import time; time.sleep(1)  # Simulate processing delay
        
        # st.success() — displays green success message box
        # UI: Green box with checkmark saying "Processed with gpt-4-turbo at temp=0.7"
        st.success(f"Processed with {model_choice} at temp={temperature}")
        
        # st.json() — displays formatted JSON data with syntax highlighting
        # UI: Collapsible JSON viewer with color-coded keys/values
        st.json({"model": model_choice, "input_length": len(user_text), "tokens": len(user_text.split()) * 2})
    else:
        # st.warning() — displays yellow warning message box
        # UI: Yellow box with warning icon saying "Please enter some text first!"
        st.warning("Please enter some text first!")

# ── Tabs ──────────────────────────────────────────────────
# st.tabs() — creates tabbed interface (like browser tabs)
# Returns list of tab objects that you can populate with content
# UI: Two clickable tabs at the top: "📊 Data" and "📈 Chart"
tab1, tab2 = st.tabs(["📊 Data", "📈 Chart"])

# "with tab1:" means this content appears only when Data tab is selected
with tab1:
    # Create sample data for demonstration
    sample_data = pd.DataFrame(np.random.randn(20, 4), columns=["A", "B", "C", "D"])
    
    # st.dataframe() — displays interactive table (can sort, scroll, select)
    # use_container_width=True → table expands to fill available space
    # UI: Excel-like table with sortable columns, scroll bars
    st.dataframe(sample_data, use_container_width=True)

# "with tab2:" means this content appears only when Chart tab is selected
with tab2:
    # st.line_chart() — quick way to create a line chart from DataFrame
    # Each column becomes a separate line in the chart
    # UI: Interactive chart with lines for A, B, C, D (can zoom, pan, hover for values)
    st.line_chart(sample_data)