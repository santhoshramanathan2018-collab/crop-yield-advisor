
import os
import json
import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Crop Yield Analysis",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# =====================================================
# SIMPLE, MODERN COLOUR THEME
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --green: #168653;
    --dark-green: #125C3B;
    --light-green: #E8F5EC;
    --mint: #F3FAF5;
    --text: #20352A;
    --muted: #718477;
    --border: #DCE9DF;
    --white: #FFFFFF;
}

/* MAIN PAGE */

.stApp {
    background: #F3FAF5;
    font-family: 'Inter', sans-serif;
    color: #20352A;
}

.block-container {
    max-width: 1400px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* HEADINGS */

h1, h2, h3, h4 {
    color: #125C3B !important;
    font-weight: 700 !important;
}

p, label, span {
    font-family: 'Inter', sans-serif;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #DCE9DF;
}

section[data-testid="stSidebar"] h2 {
    color: #168653 !important;
}

section[data-testid="stSidebar"] label {
    color: #20352A !important;
    font-weight: 600;
}

/* NAVIGATION */

div[role="radiogroup"] label {
    background: #F3FAF5;
    border-radius: 8px;
    padding: 9px;
    margin-bottom: 5px;
}

div[role="radiogroup"] label:hover {
    background: #E0F2E5;
}

/* HEADER */

.main-header {
    background: linear-gradient(110deg, #125C3B, #229B65);
    padding: 28px 32px;
    border-radius: 16px;
    margin-bottom: 25px;
    color: white;
}

.main-header h1 {
    color: white !important;
    font-size: 30px;
    margin: 0;
}

.main-header p {
    color: #E0F5E7;
    margin-top: 8px;
    font-size: 14px;
}

/* KPI CARDS */

.kpi-card {
    background: white;
    border: 1px solid #DCE9DF;
    border-radius: 13px;
    padding: 20px;
    min-height: 135px;
    box-shadow: 0 3px 12px rgba(24, 91, 56, 0.05);
    transition: 0.2s ease;
}

.kpi-card:hover {
    border-color: #168653;
    transform: translateY(-3px);
    box-shadow: 0 7px 18px rgba(24, 91, 56, 0.10);
}

.kpi-title {
    color: #718477;
    font-size: 13px;
    font-weight: 600;
}

.kpi-value {
    color: #125C3B;
    font-size: 29px;
    font-weight: 800;
    margin-top: 13px;
}

.kpi-subtitle {
    color: #8A9A8E;
    font-size: 11px;
    margin-top: 5px;
}

/* SECTION TITLES */

.section-title {
    color: #125C3B;
    font-size: 20px;
    font-weight: 700;
    margin-top: 22px;
    margin-bottom: 12px;
}

/* BUTTONS */

.stButton button,
.stDownloadButton button {
    background: #168653;
    color: white !important;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    padding: 9px 18px;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background: #125C3B;
    color: white !important;
    border: none;
}

/* INPUTS */

.stTextInput input,
.stNumberInput input {
    background: white !important;
    color: #20352A !important;
    border: 1px solid #DCE9DF !important;
    border-radius: 8px !important;
}

/* SELECT BOX */

.stSelectbox div[data-baseweb="select"],
.stMultiSelect div[data-baseweb="select"] {
    background: white !important;
    border-radius: 8px;
}

/* METRICS */

div[data-testid="stMetric"] {
    background: white;
    padding: 15px;
    border: 1px solid #DCE9DF;
    border-radius: 10px;
}

div[data-testid="stMetricLabel"] {
    color: #718477 !important;
}

div[data-testid="stMetricValue"] {
    color: #168653 !important;
}

/* CHARTS */

div[data-testid="stPlotlyChart"] {
    background: white;
    border: 1px solid #DCE9DF;
    border-radius: 12px;
    padding: 8px;
}

/* DATAFRAME */

div[data-testid="stDataFrame"] {
    border: 1px solid #DCE9DF;
    border-radius: 10px;
}

/* CHAT */

div[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid #DCE9DF;
    border-radius: 12px;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #718477;
    padding: 20px;
    border-top: 1px solid #DCE9DF;
    margin-top: 35px;
    font-size: 12px;
}

/* RESPONSIVE */

@media(max-width: 768px) {
    .main-header {
        padding: 20px;
    }

    .main-header h1 {
        font-size: 23px;
    }

    .kpi-card {
        padding: 14px;
    }

    .kpi-value {
        font-size: 23px;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# DATASET FUNCTIONS
# =====================================================

@st.cache_data
def load_csv(path):
    return pd.read_csv(path)


def clean_data(data):
    data = data.copy()

    data.columns = (
        data.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )

    return data


def find_column(data, aliases):
    for name in aliases:
        if name in data.columns:
            return name
    return None


def get_numeric(data, column):
    if column is None:
        return pd.Series(index=data.index, dtype=float)

    return pd.to_numeric(data[column], errors="coerce")


# =====================================================
# DATASET LOADING
# =====================================================

st.sidebar.markdown(
    """
    <h2>🌿 Crop Analytics</h2>
    <p style="color:#718477;font-size:12px;">
    AGRICULTURAL DATA INTELLIGENCE
    </p>
    """,
    unsafe_allow_html=True
)

st.sidebar.markdown("---")

uploaded_file = st.sidebar.file_uploader(
    "Upload crop dataset",
    type=["csv", "xlsx"]
)

try:
    if uploaded_file:
        if uploaded_file.name.endswith(".xlsx"):
            df = pd.read_excel(uploaded_file)
        else:
            df = pd.read_csv(uploaded_file)
    else:
        file_path = "data/crop_yield.csv"

        if not os.path.exists(file_path):
            file_path = "crop_yield.csv"

        if os.path.exists(file_path):
            df = load_csv(file_path)
        else:
            df = pd.DataFrame()

except Exception as error:
    st.error(f"Dataset loading error: {error}")
    st.stop()


if df.empty:
    st.markdown("""
    <div class="main-header">
        <h1>🌿 Crop Yield Analysis</h1>
        <p>Understand agricultural performance through data.</p>
    </div>
    """, unsafe_allow_html=True)

    st.warning("Please upload your crop dataset using the sidebar.")
    st.stop()


df = clean_data(df)


# =====================================================
# COLUMN DETECTION
# =====================================================

district_col = find_column(
    df, ["district", "district_name", "location"]
)

crop_col = find_column(
    df, ["crop", "crop_name", "crop_type"]
)

season_col = find_column(
    df, ["season", "crop_season"]
)

yield_col = find_column(
    df, [
        "yield",
        "crop_yield",
        "yield_per_hectare",
        "yield_ton_per_hectare"
    ]
)

production_col = find_column(
    df, ["production", "total_production"]
)

area_col = find_column(
    df, ["area", "cultivated_area", "area_hectares"]
)

year_col = find_column(
    df, ["year", "crop_year"]
)


# =====================================================
# SIDEBAR NAVIGATION
# =====================================================

st.sidebar.markdown("### MENU")

page = st.sidebar.radio(
    "Select Page",
    [
        "Overview",
        "Crop Explorer",
        "District Insights",
        "Low Yield Monitor",
        "AI Advisory",
        "AI Chatbot",
        "Dataset"
    ],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")

st.sidebar.caption("Crop Yield Analysis")


# =====================================================
# PAGE HEADER
# =====================================================

st.markdown("""
<div class="main-header">
    <h1>🌱 Crop Yield Analysis</h1>
    <p>
        Smart agricultural insights | Crop performance |
        District analysis
    </p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# FILTERS
# =====================================================

with st.container(border=True):

    st.markdown("### 🔍 Data Filters")

    col1, col2, col3 = st.columns(3)

    selected_districts = []
    selected_crops = []
    selected_seasons = []

    if district_col:
        districts = sorted(
            df[district_col].dropna().astype(str).unique()
        )

        selected_districts = col1.multiselect(
            "Select District",
            districts,
            default=districts
        )

    if crop_col:
        crops = sorted(
            df[crop_col].dropna().astype(str).unique()
        )

        selected_crops = col2.multiselect(
            "Select Crop",
            crops,
            default=crops
        )

    if season_col:
        seasons = sorted(
            df[season_col].dropna().astype(str).unique()
        )

        selected_seasons = col3.multiselect(
            "Select Season",
            seasons,
            default=seasons
        )


# =====================================================
# APPLY FILTERS
# =====================================================

filtered_df = df.copy()

if district_col:
    filtered_df = filtered_df[
        filtered_df[district_col].astype(str).isin(
            selected_districts
        )
    ]

if crop_col:
    filtered_df = filtered_df[
        filtered_df[crop_col].astype(str).isin(
            selected_crops
        )
    ]

if season_col:
    filtered_df = filtered_df[
        filtered_df[season_col].astype(str).isin(
            selected_seasons
        )
    ]

st.caption(
    f"Showing {len(filtered_df):,} of {len(df):,} records"
)

if filtered_df.empty:
    st.warning("No data available for these filters.")
    st.stop()


# =====================================================
# CALCULATE KPI VALUES
# =====================================================

total_records = len(filtered_df)

average_yield = (
    get_numeric(filtered_df, yield_col).mean()
    if yield_col else None
)

total_production = (
    get_numeric(filtered_df, production_col).sum()
    if production_col else None
)

total_area = (
    get_numeric(filtered_df, area_col).sum()
    if area_col else None
)

district_count = (
    filtered_df[district_col].nunique()
    if district_col else 0
)

crop_count = (
    filtered_df[crop_col].nunique()
    if crop_col else 0
)


# =====================================================
# KPI CARD
# =====================================================

def show_card(title, value, subtitle):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-title">{title}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# CHART SETTINGS
# =====================================================

palette = [
    "#168653",
    "#54B77A",
    "#A4D9B5",
    "#F0B44D",
    "#70A8D8"
]

chart_layout = {
    "paper_bgcolor": "white",
    "plot_bgcolor": "white",
    "font": {"color": "#20352A"},
    "margin": dict(l=25, r=25, t=55, b=25)
}


# =====================================================
# OVERVIEW
# =====================================================

if page == "Overview":

    st.markdown("## Performance Overview")

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        show_card(
            "Total Records",
            f"{total_records:,}",
            "Dataset entries"
        )

    with k2:
        show_card(
            "Average Yield",
            f"{average_yield:.2f}" if average_yield is not None else "N/A",
            "Average yield value"
        )

    with k3:
        show_card(
            "Production",
            f"{total_production:,.2f}"
            if total_production is not None else "N/A",
            "Total production"
        )

    with k4:
        show_card(
            "Districts",
            f"{district_count:,}" if district_col else "N/A",
            "Districts covered"
        )

    st.markdown("## Crop Performance")

    left, right = st.columns(2)

    if crop_col and yield_col:

        with left:

            temp = filtered_df.copy()
            temp[yield_col] = get_numeric(temp, yield_col)

            crop_summary = (
                temp.groupby(crop_col)[yield_col]
                .mean()
                .dropna()
                .reset_index()
            )

            fig = px.bar(
                crop_summary,
                x=crop_col,
                y=yield_col,
                color=crop_col,
                color_discrete_sequence=palette,
                title="Average Yield by Crop"
            )

            fig.update_layout(**chart_layout)

            st.plotly_chart(fig, use_container_width=True)

    if district_col and production_col:

        with right:

            temp = filtered_df.copy()
            temp[production_col] = get_numeric(
                temp, production_col
            )

            district_summary = (
                temp.groupby(district_col)[production_col]
                .sum()
                .reset_index()
                .sort_values(production_col, ascending=False)
            )

            fig = px.bar(
                district_summary,
                x=district_col,
                y=production_col,
                color_discrete_sequence=palette,
                title="Production by District"
            )

            fig.update_layout(**chart_layout)

            st.plotly_chart(fig, use_container_width=True)

    if year_col and yield_col:

        st.markdown("## Production Trend")

        temp = filtered_df.copy()
        temp[yield_col] = get_numeric(temp, yield_col)

        trend = (
            temp.groupby(year_col)[yield_col]
            .mean()
            .dropna()
            .reset_index()
            .sort_values(year_col)
        )

        fig = px.line(
            trend,
            x=year_col,
            y=yield_col,
            markers=True,
            color_discrete_sequence=["#168653"],
            title="Average Yield Over Time"
        )

        fig.update_layout(**chart_layout)

        st.plotly_chart(fig, use_container_width=True)


# =====================================================
# CROP EXPLORER
# =====================================================

elif page == "Crop Explorer":

    st.title("🌾 Crop Explorer")

    if crop_col:

        crop_list = sorted(
            filtered_df[crop_col].dropna().unique()
        )

        selected_crop = st.selectbox(
            "Choose a crop",
            crop_list
        )

        crop_data = filtered_df[
            filtered_df[crop_col] == selected_crop
        ]

        a, b, c = st.columns(3)

        a.metric("Records", len(crop_data))

        if yield_col:
            avg = get_numeric(crop_data, yield_col).mean()
            b.metric("Average Yield", f"{avg:.2f}")

        if production_col:
            production = get_numeric(
                crop_data, production_col
            ).sum()
            c.metric("Production", f"{production:,.2f}")

        if district_col and yield_col:

            fig = px.bar(
                crop_data,
                x=district_col,
                y=yield_col,
                color_discrete_sequence=palette,
                title=f"{selected_crop} by District"
            )

            fig.update_layout(**chart_layout)

            st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            crop_data,
            use_container_width=True
        )

    else:
        st.warning("Crop column not found.")


# =====================================================
# DISTRICT INSIGHTS
# =====================================================

elif page == "District Insights":

    st.title("📍 District Insights")

    if district_col:

        district_summary = (
            filtered_df.groupby(district_col)
            .size()
            .reset_index(name="Records")
        )

        fig = px.pie(
            district_summary,
            names=district_col,
            values="Records",
            hole=0.5,
            color_discrete_sequence=palette,
            title="District Distribution"
        )

        fig.update_layout(**chart_layout)

        st.plotly_chart(fig, use_container_width=True)

        if yield_col:

            temp = filtered_df.copy()
            temp[yield_col] = get_numeric(temp, yield_col)

            ranking = (
                temp.groupby(district_col)[yield_col]
                .mean()
                .dropna()
                .reset_index()
                .sort_values(yield_col, ascending=False)
            )

            fig = px.bar(
                ranking,
                x=district_col,
                y=yield_col,
                color_discrete_sequence=palette,
                title="District Yield Ranking"
            )

            fig.update_layout(**chart_layout)

            st.plotly_chart(fig, use_container_width=True)

            st.dataframe(ranking, use_container_width=True)

    else:
        st.warning("District column not found.")


# =====================================================
# LOW YIELD MONITOR
# =====================================================

elif page == "Low Yield Monitor":

    st.title("⚠️ Low Yield Monitor")

    if yield_col:

        temp = filtered_df.copy()
        temp[yield_col] = get_numeric(temp, yield_col)

        values = temp[yield_col].dropna()

        if not values.empty:

            low_threshold = float(values.quantile(0.25))
            minimum = float(values.min())
            maximum = float(values.max())

            if minimum < maximum:

                threshold = st.slider(
                    "Low yield threshold",
                    min_value=minimum,
                    max_value=maximum,
                    value=low_threshold
                )

            else:
                threshold = minimum

            low_records = temp[
                temp[yield_col] <= threshold
            ]

            st.metric(
                "Low Yield Records",
                len(low_records)
            )

            if len(low_records):
                st.warning("Records below the selected threshold")
                st.dataframe(
                    low_records,
                    use_container_width=True
                )
            else:
                st.success("No low-yield records found.")

        else:
            st.info("No valid yield values found.")

    else:
        st.warning("Yield column not found.")


# =====================================================
# AI ADVISORY
# =====================================================

elif page == "AI Advisory":

    st.title("🤖 Agricultural Advisory")

    st.write(
        "Explore simple statistical observations from your dataset."
    )

    if st.button("Generate Advisory"):

        if yield_col:

            values = get_numeric(
                filtered_df, yield_col
            ).dropna()

            if not values.empty:

                st.success("Analysis generated")

                st.info(
                    f"Average yield: {values.mean():.2f}"
                )

                st.write(
                    f"Highest yield: {values.max():.2f}"
                )

                st.write(
                    f"Lowest yield: {values.min():.2f}"
                )

                if crop_col:

                    temp = filtered_df.copy()
                    temp["_yield"] = get_numeric(temp, yield_col)

                    crop_avg = (
                        temp.groupby(crop_col)["_yield"]
                        .mean()
                        .dropna()
                    )

                    if not crop_avg.empty:
                        st.write(
                            "Highest average-yield crop: "
                            f"**{crop_avg.idxmax()}**"
                        )

                st.caption(
                    "These are dataset observations, not "
                    "personalized agricultural recommendations."
                )

            else:
                st.warning("No valid yield data.")

        else:
            st.warning("Yield column not found.")


# =====================================================
# AI CHATBOT
# =====================================================

elif page == "AI Chatbot":

    st.title("💬 Crop Analytics Assistant")

    st.write(
        "Ask questions about crops, districts, production and yield."
    )

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if not GROQ_API_KEY:
        st.warning(
            "Add GROQ_API_KEY to your .env file to activate AI."
        )

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input(
        "Ask your agricultural question..."
    )

    if prompt:

        st.session_state.chat_history.append({
            "role": "user",
            "content": prompt
        })

        if not GROQ_API_KEY:

            answer = (
                "The AI service is not configured. "
                "Please add your Groq API key to the .env file."
            )

        else:

            try:

                from groq import Groq

                client = Groq(api_key=GROQ_API_KEY)

                context = {
                    "records": len(filtered_df),
                    "average_yield": (
                        float(average_yield)
                        if average_yield is not None
                        and pd.notna(average_yield)
                        else None
                    ),
                    "total_production": (
                        float(total_production)
                        if total_production is not None
                        else None
                    ),
                    "districts": district_count,
                    "crops": crop_count
                }

                messages = [
                    {
                        "role": "system",
                        "content": (
                            "You are a helpful agricultural data "
                            "assistant. Answer clearly using the "
                            "provided dataset summary. Do not invent "
                            "statistics. If information is missing, "
                            "say so. Distinguish data observations "
                            "from farming advice."
                        )
                    },
                    {
                        "role": "system",
                        "content": (
                            "Current filtered dataset summary: "
                            + json.dumps(context)
                        )
                    }
                ]

                messages.extend(
                    st.session_state.chat_history[-9:-1]
                )

                messages.append({
                    "role": "user",
                    "content": prompt
                })

                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=messages,
                    temperature=0.4,
                    max_tokens=800
                )

                answer = response.choices[0].message.content

            except Exception as error:

                answer = (
                    "Unable to connect to the AI service. "
                    f"Please check your API key and connection. "
                    f"Details: {error}"
                )

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })

        st.rerun()

    if st.button("Clear Conversation"):
        st.session_state.chat_history = []
        st.rerun()


# =====================================================
# DATASET EXPLORER
# =====================================================

elif page == "Dataset":

    st.title("📁 Dataset Explorer")

    a, b, c = st.columns(3)

    a.metric("Total Rows", len(filtered_df))
    b.metric("Total Columns", len(filtered_df.columns))
    c.metric(
        "Missing Values",
        int(filtered_df.isna().sum().sum())
    )

    st.markdown("### Dataset Preview")

    st.dataframe(
        filtered_df,
        use_container_width=True,
        height=400
    )

    st.markdown("### Column Information")

    info = pd.DataFrame({
        "Column": filtered_df.columns,
        "Data Type": filtered_df.dtypes.astype(str).values,
        "Missing Values": filtered_df.isna().sum().values,
        "Unique Values": filtered_df.nunique().values
    })

    st.dataframe(
        info,
        use_container_width=True
    )

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇️ Download Dataset",
        data=csv,
        file_name="crop_yield_analysis.csv",
        mime="text/csv"
    )


# =====================================================
# FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    Crop Yield Analysis | Agricultural Data Insights
</div>
""", unsafe_allow_html=True)

