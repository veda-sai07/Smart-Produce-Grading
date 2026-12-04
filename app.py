import streamlit as st
from PIL import Image
import numpy as np
import cv2
from datetime import datetime
import pandas as pd
import sqlite3
import os


# ============================================================
# AI-BASED SMART PRODUCE GRADING & FAIR PRICING SYSTEM
# ============================================================


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Smart Produce Grading",
    page_icon="🌱",
    layout="wide"
)


# ============================================================
# 2. DATABASE SETUP
# ============================================================

DATABASE_FOLDER = "database"

# Automatically create database folder
os.makedirs(
    DATABASE_FOLDER,
    exist_ok=True
)

DB_PATH = os.path.join(
    DATABASE_FOLDER,
    "market.db"
)


def get_connection():

    conn = sqlite3.connect(
        DB_PATH
    )

    return conn


# ============================================================
# 3. CREATE DATABASE TABLES
# ============================================================

def create_tables():

    conn = get_connection()

    cursor = conn.cursor()

    # Farmers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS farmers (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL,

            phone TEXT,

            location TEXT
        )
    """)

    # Produce table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produce (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            farmer_id INTEGER,

            produce_name TEXT NOT NULL,

            grade TEXT,

            quality_score REAL,

            confidence REAL,

            date_time TEXT,

            FOREIGN KEY (farmer_id)
            REFERENCES farmers(id)
        )
    """)

    # Market prices table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS market_prices (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            produce_name TEXT NOT NULL,

            market_name TEXT NOT NULL,

            price REAL,

            date TEXT
        )
    """)

    # Grading reports table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS grading_reports (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            produce_id INTEGER,

            recommended_price REAL,

            recommended_market TEXT,

            report_date TEXT,

            FOREIGN KEY (produce_id)
            REFERENCES produce(id)
        )
    """)

    conn.commit()

    conn.close()


# Create tables
create_tables()


# ============================================================
# 4. SESSION STATE
# ============================================================

if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False

if "grade" not in st.session_state:
    st.session_state.grade = None

if "score" not in st.session_state:
    st.session_state.score = None

if "confidence" not in st.session_state:
    st.session_state.confidence = None

if "brightness" not in st.session_state:
    st.session_state.brightness = None

if "sharpness" not in st.session_state:
    st.session_state.sharpness = None

if "saturation" not in st.session_state:
    st.session_state.saturation = None

if "recommended_price" not in st.session_state:
    st.session_state.recommended_price = None

if "best_market" not in st.session_state:
    st.session_state.best_market = None

if "best_price" not in st.session_state:
    st.session_state.best_price = None

if "market_prices" not in st.session_state:
    st.session_state.market_prices = {}

if "produce_analyzed" not in st.session_state:
    st.session_state.produce_analyzed = None


# ============================================================
# 5. DATABASE FUNCTIONS
# ============================================================

def save_farmer(
    name,
    phone,
    location
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO farmers
        (
            name,
            phone,
            location
        )

        VALUES (?, ?, ?)
        """,

        (
            name,
            phone,
            location
        )
    )

    farmer_id = cursor.lastrowid

    conn.commit()

    conn.close()

    return farmer_id


# ------------------------------------------------------------
# SAVE PRODUCE
# ------------------------------------------------------------

def save_produce(

    farmer_id,

    produce_name,

    grade,

    quality_score,

    confidence

):

    conn = get_connection()

    cursor = conn.cursor()

    date_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO produce
        (
            farmer_id,
            produce_name,
            grade,
            quality_score,
            confidence,
            date_time
        )

        VALUES (?, ?, ?, ?, ?, ?)
        """,

        (
            farmer_id,
            produce_name,
            grade,
            quality_score,
            confidence,
            date_time
        )
    )

    produce_id = cursor.lastrowid

    conn.commit()

    conn.close()

    return produce_id


# ------------------------------------------------------------
# SAVE REPORT
# ------------------------------------------------------------

def save_report(

    produce_id,

    recommended_price,

    recommended_market

):

    conn = get_connection()

    cursor = conn.cursor()

    report_date = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO grading_reports
        (
            produce_id,
            recommended_price,
            recommended_market,
            report_date
        )

        VALUES (?, ?, ?, ?)
        """,

        (
            produce_id,
            recommended_price,
            recommended_market,
            report_date
        )
    )

    conn.commit()

    conn.close()


# ------------------------------------------------------------
# GET DATABASE RECORDS
# ------------------------------------------------------------

def get_grading_records():

    conn = get_connection()

    query = """
        SELECT

            p.id AS Record_ID,

            f.name AS Farmer,

            f.phone AS Phone,

            f.location AS Location,

            p.produce_name AS Produce,

            p.grade AS Grade,

            p.quality_score AS Quality_Score,

            p.confidence AS AI_Confidence,

            p.date_time AS Date_Time,

            r.recommended_price AS Recommended_Price,

            r.recommended_market AS Recommended_Market,

            r.report_date AS Report_Date

        FROM produce p

        JOIN farmers f

        ON p.farmer_id = f.id

        LEFT JOIN grading_reports r

        ON p.id = r.produce_id

        ORDER BY p.id DESC
    """

    df = pd.read_sql_query(
        query,
        conn
    )

    conn.close()

    return df


# ============================================================
# 6. TITLE
# ============================================================

st.title(
    "🌱 AI-Based Smart Produce Grading & Fair Pricing System"
)

st.write(
    "AI-assisted produce grading, fair pricing, "
    "market recommendation and digital record system."
)

st.divider()


# ============================================================
# 7. SIDEBAR
# ============================================================

st.sidebar.title(
    "🌾 Farmer Panel"
)


st.sidebar.subheader(
    "👨‍🌾 Farmer Details"
)


farmer_name = st.sidebar.text_input(
    "Farmer Name"
)


farmer_phone = st.sidebar.text_input(
    "Phone Number"
)


farmer_location = st.sidebar.text_input(
    "Location"
)


# ============================================================
# PRODUCE SELECTION
# ============================================================

st.sidebar.subheader(
    "🥕 Produce Details"
)


produce = st.sidebar.selectbox(

    "Select Produce",

    [
        "Tomato",
        "Potato",
        "Onion",
        "Mango",
        "Apple",
        "Banana"
    ]
)


# ============================================================
# SAVE FARMER BUTTON
# ============================================================

if st.sidebar.button(
    "💾 Save Farmer"
):

    if farmer_name.strip() != "":

        farmer_id = save_farmer(

            farmer_name,

            farmer_phone,

            farmer_location
        )

        st.sidebar.success(
            f"Farmer saved! ID: {farmer_id}"
        )

    else:

        st.sidebar.error(
            "Please enter farmer name."
        )


st.sidebar.divider()


# ============================================================
# SYSTEM WORKFLOW
# ============================================================

st.sidebar.subheader(
    "🔄 System Workflow"
)

st.sidebar.write(
    "1️⃣ Farmer Details"
)

st.sidebar.write(
    "2️⃣ Upload Produce"
)

st.sidebar.write(
    "3️⃣ AI Quality Analysis"
)

st.sidebar.write(
    "4️⃣ Grade A / B / C"
)

st.sidebar.write(
    "5️⃣ Fair Price"
)

st.sidebar.write(
    "6️⃣ Market Recommendation"
)

st.sidebar.write(
    "7️⃣ Save Digital Report"
)


# ============================================================
# 8. BASE PRICES
# ============================================================

base_prices = {

    "Tomato": 40,

    "Potato": 35,

    "Onion": 30,

    "Mango": 80,

    "Apple": 120,

    "Banana": 45
}


# ============================================================
# 9. GRADE MULTIPLIERS
# ============================================================

grade_multiplier = {

    "A": 1.20,

    "B": 1.00,

    "C": 0.80
}


# ============================================================
# 10. MARKET MULTIPLIERS
# ============================================================

markets = {

    "Hyderabad Mandi": 1.08,

    "Bowenpally Market": 1.04,

    "Gaddiannaram Market": 1.00,

    "Local Market": 0.94
}


# ============================================================
# 11. IMAGE ANALYSIS
# ============================================================

def analyze_image(image):

    img = np.array(image)

    img = cv2.cvtColor(
        img,
        cv2.COLOR_RGB2BGR
    )

    img = cv2.resize(
        img,
        (224, 224)
    )

    # Brightness
    gray = cv2.cvtColor(
        img,
        cv2.COLOR_BGR2GRAY
    )

    brightness = np.mean(
        gray
    )

    # Sharpness
    sharpness = cv2.Laplacian(
        gray,
        cv2.CV_64F
    ).var()

    # Saturation
    hsv = cv2.cvtColor(
        img,
        cv2.COLOR_BGR2HSV
    )

    saturation = np.mean(
        hsv[:, :, 1]
    )

    # Scores
    brightness_score = max(

        0,

        100 -
        abs(brightness - 125) * 0.8
    )

    sharpness_score = min(

        100,

        sharpness / 3
    )

    saturation_score = min(

        100,

        saturation / 2.55
    )

    # Final score
    score = (

        brightness_score * 0.40

        +

        sharpness_score * 0.30

        +

        saturation_score * 0.30
    )

    score = max(
        0,
        min(score, 100)
    )

    # Grade
    if score >= 72:

        grade = "A"

    elif score >= 48:

        grade = "B"

    else:

        grade = "C"

    # Confidence
    confidence = min(

        96,

        max(

            60,

            55 +
            abs(score - 50) * 0.65
        )
    )

    return (

        grade,

        round(score, 2),

        round(confidence, 2),

        round(brightness, 2),

        round(sharpness, 2),

        round(saturation, 2)
    )


# ============================================================
# 12. UPLOAD IMAGE
# ============================================================

st.header(
    "📷 Upload Produce Image"
)


uploaded_file = st.file_uploader(

    "Upload an image of the produce",

    type=[
        "jpg",
        "jpeg",
        "png"
    ]
)


# ============================================================
# 13. DISPLAY IMAGE
# ============================================================

if uploaded_file is not None:

    image = Image.open(
        uploaded_file
    ).convert("RGB")


    st.subheader(
        "🖼️ Uploaded Produce"
    )


    st.image(

        image,

        caption=f"{produce} Image",

        width=400
    )


    st.divider()


    # ========================================================
    # ANALYZE BUTTON
    # ========================================================

    if st.button(

        "🔍 Analyze Produce",

        use_container_width=True
    ):

        (
            grade,
            score,
            confidence,
            brightness,
            sharpness,
            saturation
        ) = analyze_image(
            image
        )


        # ----------------------------------------------------
        # STORE ANALYSIS IN SESSION STATE
        # ----------------------------------------------------

        st.session_state.analysis_done = True

        st.session_state.grade = grade

        st.session_state.score = score

        st.session_state.confidence = confidence

        st.session_state.brightness = brightness

        st.session_state.sharpness = sharpness

        st.session_state.saturation = saturation

        st.session_state.produce_analyzed = produce


        # ----------------------------------------------------
        # FAIR PRICE
        # ----------------------------------------------------

        base_price = base_prices[
            produce
        ]


        recommended_price = (

            base_price *

            grade_multiplier[
                grade
            ]
        )


        st.session_state.recommended_price = round(
            recommended_price,
            2
        )


        # ----------------------------------------------------
        # MARKET PRICES
        # ----------------------------------------------------

        market_prices = {}


        for market, multiplier in markets.items():

            market_price = (

                recommended_price *

                multiplier
            )

            market_prices[market] = round(
                market_price,
                2
            )


        st.session_state.market_prices = market_prices


        # ----------------------------------------------------
        # BEST MARKET
        # ----------------------------------------------------

        best_market = max(

            market_prices,

            key=market_prices.get
        )


        st.session_state.best_market = best_market

        st.session_state.best_price = market_prices[
            best_market
        ]


# ============================================================
# 14. DISPLAY ANALYSIS RESULT
# ============================================================

if st.session_state.analysis_done:

    grade = st.session_state.grade

    score = st.session_state.score

    confidence = st.session_state.confidence

    brightness = st.session_state.brightness

    sharpness = st.session_state.sharpness

    saturation = st.session_state.saturation

    recommended_price = (
        st.session_state.recommended_price
    )

    best_market = (
        st.session_state.best_market
    )

    best_price = (
        st.session_state.best_price
    )

    market_prices = (
        st.session_state.market_prices
    )


    # ========================================================
    # AI QUALITY ANALYSIS
    # ========================================================

    st.header(
        "🤖 AI Quality Analysis"
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "Produce Grade",
            grade
        )


    with col2:

        st.metric(
            "Quality Score",
            f"{score}/100"
        )


    with col3:

        st.metric(
            "AI Confidence",
            f"{confidence}%"
        )


    # Quality message

    if grade == "A":

        st.success(
            "🌟 Excellent quality produce."
        )

    elif grade == "B":

        st.warning(
            "👍 Medium quality produce."
        )

    else:

        st.error(
            "⚠️ Lower quality produce."
        )


    # ========================================================
    # IMAGE ANALYSIS DETAILS
    # ========================================================

    with st.expander(
        "🔬 View Image Analysis Details"
    ):

        col1, col2, col3 = st.columns(3)


        with col1:

            st.write(
                "**Brightness**"
            )

            st.write(
                brightness
            )


        with col2:

            st.write(
                "**Sharpness**"
            )

            st.write(
                sharpness
            )


        with col3:

            st.write(
                "**Saturation**"
            )

            st.write(
                saturation
            )


    st.divider()


    # ========================================================
    # FAIR PRICE
    # ========================================================

    st.header(
        "💰 Fair Price Recommendation"
    )


    base_price = base_prices[
        produce
    ]


    col1, col2 = st.columns(2)


    with col1:

        st.metric(

            "Base Price",

            f"₹{base_price:.2f}/kg"
        )


    with col2:

        st.metric(

            "Recommended Price",

            f"₹{recommended_price:.2f}/kg"
        )


    st.info(

        f"{produce} Grade {grade} → "

        f"Recommended price: "

        f"₹{recommended_price:.2f}/kg"
    )


    st.divider()


    # ========================================================
    # MARKET COMPARISON
    # ========================================================

    st.header(
        "🏪 Market Price Comparison"
    )


    market_data = []


    for market, price in market_prices.items():

        market_data.append({

            "Market":
            market,

            "Estimated Price (₹/kg)":
            price
        })


    market_df = pd.DataFrame(
        market_data
    )


    st.dataframe(

        market_df,

        use_container_width=True,

        hide_index=True
    )


    st.success(

        f"🏆 Suggested Market: "

        f"{best_market} "

        f"— ₹{best_price:.2f}/kg"
    )


    st.divider()


    # ========================================================
    # SAVE GRADING RESULT
    # ========================================================

    st.header(
        "💾 Save Grading Result"
    )


    if st.button(

        "Save Result to Database",

        use_container_width=True,

        key="save_result_button"
    ):

        if farmer_name.strip() == "":

            st.warning(
                "Please enter Farmer Name in the sidebar."
            )

        else:

            # ------------------------------------------------
            # SAVE FARMER
            # ------------------------------------------------

            farmer_id = save_farmer(

                farmer_name,

                farmer_phone,

                farmer_location
            )


            # ------------------------------------------------
            # SAVE PRODUCE
            # ------------------------------------------------

            produce_id = save_produce(

                farmer_id,

                produce,

                grade,

                score,

                confidence
            )


            # ------------------------------------------------
            # SAVE REPORT
            # ------------------------------------------------

            save_report(

                produce_id,

                recommended_price,

                best_market
            )


            # ------------------------------------------------
            # SUCCESS
            # ------------------------------------------------

            st.success(
                "✅ Grading result saved successfully!"
            )

            st.info(
                f"Database Record ID: {produce_id}"
            )


    st.divider()


    # ========================================================
    # DIGITAL GRADING REPORT
    # ========================================================

    st.header(
        "📄 Digital Grading Report"
    )


    current_time = datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )


    report = pd.DataFrame({

        "Date & Time":
        [current_time],

        "Produce":
        [produce],

        "Grade":
        [grade],

        "Quality Score":
        [score],

        "AI Confidence":
        [f"{confidence}%"],

        "Base Price":
        [f"₹{base_price:.2f}/kg"],

        "Recommended Price":
        [f"₹{recommended_price:.2f}/kg"],

        "Suggested Market":
        [best_market],

        "Market Price":
        [f"₹{best_price:.2f}/kg"]
    })


    st.dataframe(

        report,

        use_container_width=True,

        hide_index=True
    )


    # ========================================================
    # DOWNLOAD REPORT
    # ========================================================

    report_csv = report.to_csv(
        index=False
    )


    st.download_button(

        label="⬇️ Download Report",

        data=report_csv,

        file_name=
        "produce_grading_report.csv",

        mime="text/csv",

        use_container_width=True
    )


# ============================================================
# 15. DATABASE DASHBOARD
# ============================================================

st.divider()

st.header(
    "📊 Database Dashboard"
)


records = get_grading_records().drop(columns=["Phone"])

if not records.empty:

    # --------------------------------------------------------
    # DASHBOARD METRICS
    # --------------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)


    with col1:

        st.metric(

            "Total Records",

            len(records)
        )


    with col2:

        st.metric(

            "Grade A",

            len(
                records[
                    records["Grade"] == "A"
                ]
            )
        )


    with col3:

        st.metric(

            "Grade B",

            len(
                records[
                    records["Grade"] == "B"
                ]
            )
        )


    with col4:

        st.metric(

            "Grade C",

            len(
                records[
                    records["Grade"] == "C"
                ]
            )
        )


    # --------------------------------------------------------
    # RECORD TABLE
    # --------------------------------------------------------

    st.subheader(
        "📋 Saved Grading Records"
    )


    st.dataframe(

        records,

        use_container_width=True,

        hide_index=True
    )


    # --------------------------------------------------------
    # DOWNLOAD RECORDS
    # --------------------------------------------------------

    database_csv = records.to_csv(
        index=False
    )


    st.download_button(

        "⬇️ Download All Database Records",

        database_csv,

        file_name=
        "all_produce_records.csv",

        mime="text/csv"
    )


else:

    st.info(

        "No grading records available yet. "
        "Analyze and save a produce result first."
    )


# ============================================================
# 16. SYSTEM FLOW
# ============================================================

st.divider()

st.header(
    "🔄 System Flow"
)


st.code(
"""
             FARMER
                ↓
        FARMER INFORMATION
                ↓
        UPLOAD PRODUCE IMAGE
                ↓
         IMAGE PROCESSING
                ↓
       AI QUALITY ANALYSIS
                ↓
           GRADE A/B/C
                ↓
       FAIR PRICE CALCULATION
                ↓
       MARKET COMPARISON
                ↓
       MARKET RECOMMENDATION
                ↓
        DIGITAL GRADING REPORT
                ↓
          SQLITE DATABASE
                ↓
        DATABASE DASHBOARD
"""
)


# ============================================================
# 17. PSE MODULE INTEGRATION
# ============================================================

st.divider()

st.header(
    "📚 PSE Module Integration"
)


col1, col2 = st.columns(2)


with col1:

    st.subheader(
        "Module 1 – Problem"
    )

    st.write(
        "Inconsistent manual grading, "
        "unfair pricing and lack of transparency."
    )


    st.subheader(
        "Module 2 – System Mapping"
    )

    st.write(
        "Bottlenecks include manual inspection, "
        "human judgement, delays and lack of "
        "digital records."
    )


    st.subheader(
        "Module 3 – Systems Thinking"
    )

    st.write(
        "AI-based standardized grading acts as "
        "a leverage point in the system."
    )


with col2:

    st.subheader(
        "Module 4 – Proposed Solution"
    )

    st.write(
        "AI grading + fair pricing + "
        "market recommendation + digital records."
    )


    st.subheader(
        "Module 5 – Prototype"
    )

    st.write(
        "The prototype demonstrates the proposed "
        "workflow and stores results in SQLite."
    )


# ============================================================
# 18. REINFORCING LOOP
# ============================================================

st.header(
    "🔁 Reinforcing Loop – R1"
)


st.code(
"""
AI Grading Accuracy
        ↓
Grading Consistency
        ↓
Fewer Quality Disputes
        ↓
Farmer Trust
        ↓
AI Adoption
        ↓
More Quality Data
        ↓
AI Grading Accuracy
        ↺
"""
)


# ============================================================
# 19. BALANCING LOOP
# ============================================================

st.header(
    "🔁 Balancing Loop – B1"
)


st.code(
"""
Quality Disputes
        ↓
Need for Standardized Grading
        ↓
AI-Based Grading
        ↓
Grading Consistency
        ↓
Fewer Quality Disputes
        ↺
"""
)


# ============================================================
# 20. SYSTEM ARCHETYPE
# ============================================================

st.header(
    "⚙️ System Archetype"
)


st.success(
    "Shifting the Burden"
)


st.write(
    "Short-term approach:"
)


st.code(
"""
Manual Inspection
       ↓
Quick Grading
       ↓
Negotiation
       ↓
Sale
"""
)


st.write(
    "Long-term approach:"
)


st.code(
"""
AI Grading
       ↓
Standardized Quality
       ↓
Digital Records
       ↓
Fair Price Recommendation
       ↓
Transparent Transaction
"""
)


# ============================================================
# 21. PROTOTYPE VALIDATION
# ============================================================

st.header(
    "🧪 Prototype Validation"
)


st.write(
    "**Current prototype:** "
    "AI-assisted demonstration using image features."
)


st.write(
    "**Future upgrade:** "
    "Replace the demonstration grading logic with "
    "a trained CNN/transfer-learning model."
)


validation_data = pd.DataFrame({

    "Feature": [

        "Grading",

        "Quality Records",

        "Price Recommendation",

        "Market Recommendation",

        "Farmer Information"
    ],

    "Current Prototype": [

        "AI-assisted",

        "SQLite Database",

        "Grade-based",

        "Market comparison",

        "Stored digitally"
    ]
})


st.dataframe(

    validation_data,

    use_container_width=True,

    hide_index=True
)


# ============================================================
# 22. FOOTER
# ============================================================

st.divider()

st.caption(
    "🌱 AI-Based Smart Produce Grading & Fair Pricing System"
)

st.caption(
    "Academic Prototype | SQLite Database Integrated"
)

st.caption(
    "Note: The current grading component is a prototype "
    "heuristic. A real deployment requires a trained and "
    "validated produce-quality AI model and verified "
    "market-price data."
)


