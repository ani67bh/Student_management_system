import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# layout="wide" → uses full browser width (better for data tables and charts)
st.set_page_config(page_title="Data Explorer", layout="wide")
st.title("📊 Data Explorer")

# @st.cache_data — CRITICAL for performance!
# Without this, function would re-run on EVERY button click, slider change, etc.
# With caching: runs once, stores result, returns cached result on future calls
# Cache invalidates only if function inputs change (e.g., different dataset name)
@st.cache_data
def load_dataset(name: str) -> pd.DataFrame:
    """Load a dataset — cached so it doesn't reload on every interaction."""
    if name == "Titanic":
        # sns.load_dataset() downloads data from internet (slow!)
        # Caching ensures this only happens once
        return sns.load_dataset("titanic")
    elif name == "Iris":
        return sns.load_dataset("iris")
    return pd.DataFrame()

# @st.cache_data on expensive computation
# df.describe() is fast on small data, but on 1M+ rows would be slow
# Caching prevents re-computing on every tab switch
@st.cache_data
def compute_stats(df: pd.DataFrame) -> pd.DataFrame:
    return df.describe()

# ── File Upload ───────────────────────────────────────────
# Everything in st.sidebar appears in the left collapsible panel
with st.sidebar:
    st.header("📂 Data Source")
    
    # st.radio() — creates radio buttons (mutually exclusive options)
    # Only one option can be selected at a time
    # UI: Two circular buttons, click one to select (other auto-deselects)
    data_source = st.radio("Choose source:", ["Built-in Dataset", "Upload CSV"])
    
    if data_source == "Built-in Dataset":
        # st.selectbox() — creates dropdown menu
        # UI: Click to expand, select "Titanic" or "Iris"
        dataset_name = st.selectbox("Dataset:", ["Titanic", "Iris"])
        
        # Call cached function — first time: loads data, subsequent: instant (cached)
        df = load_dataset(dataset_name)
    else:
        # st.file_uploader() — creates drag-and-drop or click-to-browse file picker
        # type=["csv"] — only allows CSV files (blocks .xlsx, .txt, etc.)
        # UI: "Browse files" button + drag-and-drop zone
        uploaded = st.file_uploader("Upload CSV", type=["csv"])
        
        if uploaded:
            # Read uploaded file into DataFrame
            # uploaded is a file-like object (BytesIO)
            df = pd.read_csv(uploaded)
            
            # st.success() — green success message box
            # uploaded.name — original filename (e.g., "sales_data.csv")
            st.success(f"Loaded: {uploaded.name}")
        else:
            # st.info() — blue info message box
            st.info("Upload a CSV file to begin")
            
            # st.stop() — stops script execution here
            # Nothing below this line will run until user uploads a file
            # Prevents errors from trying to analyze a non-existent df
            st.stop()

# ── Analysis Tabs ─────────────────────────────────────────
# Only runs if df exists and has data
if df is not None and not df.empty:
    # st.tabs() — creates tabbed interface like browser tabs or Excel sheets
    # Returns list of tab objects [tab1, tab2, tab3]
    # UI: Three clickable tabs at top: "🔍 Overview", "📈 Visualize", "🔢 Statistics"
    tab1, tab2, tab3 = st.tabs(["🔍 Overview", "📈 Visualize", "🔢 Statistics"])
    
    # "with tab1:" — content only appears when Overview tab is selected
    with tab1:
        # st.columns(3) — splits page into 3 equal-width columns
        # UI: Three side-by-side metric cards
        col1, col2, col3 = st.columns(3)
        
        col1.metric("Rows", df.shape[0])  # df.shape[0] = number of rows
        col2.metric("Columns", df.shape[1])  # df.shape[1] = number of columns
        col3.metric("Missing Values", df.isnull().sum().sum())  # Total NaN count
        
        # st.subheader() — medium-sized heading
        st.subheader("Raw Data (first 100 rows)")
        
        # st.dataframe() — interactive table viewer
        # Features: sortable columns, scrollable, searchable
        # use_container_width=True → table expands to fill available space
        # UI: Excel-like table with scroll bars, click column headers to sort
        st.dataframe(df.head(100), use_container_width=True)
    
    # "with tab2:" — content only appears when Visualize tab is selected
    with tab2:
        # select_dtypes(include="number") — gets only numeric columns (int, float)
        # Excludes text, dates, booleans
        numeric_cols = df.select_dtypes(include="number").columns.tolist()
        
        # Need at least 2 numeric columns to make a scatter plot (X and Y axes)
        if len(numeric_cols) >= 2:
            # st.selectbox() — dropdown menu for X axis column selection
            # UI: Click dropdown, see list of numeric column names, select one
            col_x = st.selectbox("X axis:", numeric_cols)
            
            # index=1 → defaults to second column (so X and Y are different by default)
            # Prevents selecting same column for both axes
            col_y = st.selectbox("Y axis:", numeric_cols, index=1 if len(numeric_cols) > 1 else 0)
            
            # Create matplotlib scatter plot
            fig, ax = plt.subplots()
            ax.scatter(df[col_x], df[col_y], alpha=0.6)  # alpha=0.6 → semi-transparent dots
            ax.set_xlabel(col_x)  # X-axis label
            ax.set_ylabel(col_y)  # Y-axis label
            
            # st.pyplot() — displays matplotlib figure in Streamlit
            # UI: Interactive chart (can zoom, pan, save as PNG)
            st.pyplot(fig)
        else:
            # st.warning() — yellow warning message box
            # Shows when dataset doesn't have enough numeric columns
            st.warning("Need at least 2 numeric columns for visualization")
    
    # "with tab3:" — content only appears when Statistics tab is selected
    with tab3:
        # compute_stats(df) — calls cached function (only computes once per unique df)
        # df.describe() returns: count, mean, std, min, 25%, 50%, 75%, max
        # UI: Table showing statistical summary for each numeric column
        st.dataframe(compute_stats(df), use_container_width=True)