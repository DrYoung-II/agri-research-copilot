import os

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

start_marker = 'if background_base64:'
end_marker = 'st.markdown(CUSTOM_CSS, unsafe_allow_html=True)'

start_idx = content.find(start_marker)
end_idx = content.find(end_marker)

new_css = '''if background_base64:
    bg_css = f"""
    .stApp {{
        background:
            linear-gradient(
                rgba(249, 250, 251, 0.93),
                rgba(249, 250, 251, 0.93)
            ),
            url("data:image/jpeg;base64,{background_base64}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    """
else:
    bg_css = """
    .stApp {
        background: #f9fafb;
    }
    """

CUSTOM_CSS = f"""
<style>

/* =====================================================================
   GOOGLE FONT
   ===================================================================== */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* =====================================================================
   GLOBAL RESET
   ===================================================================== */

.stApp {{
    font-family: 'Inter', sans-serif !important;
    color: #374151;
    {{bg_css.replace('.stApp {{', '').replace('}}', '')}}
}}

/* Set default text color, but do not override specific components aggressively */
.stApp p, .stApp li, .stApp span, .stApp label {{
    font-family: 'Inter', sans-serif !important;
}}

/* Main content area */
.main .block-container {{
    padding-top: 2rem;
    padding-bottom: 4rem;
    max-width: 1200px;
}}

/* Headings */
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {{
    color: #111827 !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 700 !important;
}}

/* Markdown default text */
.stMarkdown p, .stMarkdown li {{
    color: #374151 !important;
    line-height: 1.6;
}}

/* =====================================================================
   HERO BANNER
   ===================================================================== */

.hero {{
    background: linear-gradient(135deg, #14532D 0%, #166534 100%);
    padding: 48px 56px 40px;
    border-radius: 16px;
    margin-bottom: 32px;
    box-shadow: 0 10px 30px rgba(22, 101, 52, 0.15);
    color: #ffffff !important;
    position: relative;
    overflow: hidden;
}}

.hero * {{ color: #ffffff !important; }}

.hero-title {{
    font-size: 40px;
    font-weight: 700;
    letter-spacing: -1px;
    margin-bottom: 12px;
}}

.hero-subtitle {{
    font-size: 16px;
    opacity: 0.9;
    margin-bottom: 24px;
    font-weight: 400;
}}

.hero-tag {{
    display: inline-block;
    padding: 6px 16px;
    border-radius: 24px;
    background: rgba(255,255,255,0.1);
    border: 1px solid rgba(255,255,255,0.2);
    font-size: 13px;
    font-weight: 500;
    margin-right: 8px;
    margin-top: 8px;
    letter-spacing: 0.2px;
}}

/* =====================================================================
   INFO STRIP
   ===================================================================== */

.info-strip {{
    display: flex;
    align-items: center;
    gap: 24px;
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: 16px 28px;
    margin-bottom: 32px;
    flex-wrap: wrap;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
}}

.info-item {{
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 14px;
    color: #374151 !important;
}}

.info-dot {{
    width: 8px; height: 8px;
    border-radius: 50%;
    background: #16a34a;
    flex-shrink: 0;
}}

.info-dot.offline {{ background: #dc2626; }}

.info-label {{
    font-weight: 500;
    color: #6b7280 !important;
    margin-right: 4px;
}}

.info-value {{
    font-weight: 600;
    color: #111827 !important;
}}

.info-sep {{
    width: 1px;
    height: 24px;
    background: #e5e7eb;
}}

/* =====================================================================
   SECTION HEADINGS
   ===================================================================== */

.section-title {{
    color: #111827 !important;
    font-size: 22px;
    font-weight: 700;
    margin-top: 16px;
    margin-bottom: 8px;
    letter-spacing: -0.3px;
}}

.section-subtitle {{
    color: #4b5563 !important;
    font-size: 15px;
    margin-bottom: 24px;
    line-height: 1.6;
}}

/* =====================================================================
   STATUS BADGES
   ===================================================================== */

.status-badge {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 600;
}}

.status-online {{
    background: #dcfce7;
    color: #166534 !important;
    border: 1px solid #bbf7d0;
}}

.status-offline {{
    background: #fee2e2;
    color: #991b1b !important;
    border: 1px solid #fecaca;
}}

/* =====================================================================
   UPLOAD WIDGET
   ===================================================================== */

[data-testid="stFileUploader"] {{
    background: #ffffff !important;
    border: 1px dashed #9ca3af !important;
    border-radius: 12px !important;
    padding: 12px 16px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.02);
}}

[data-testid="stFileUploader"] section {{
    background: #ffffff !important;
    border: none !important;
}}

[data-testid="stFileUploaderDropzone"] {{
    background: #f8fafc !important;
    border: 1px dashed #cbd5e1 !important;
    border-radius: 8px !important;
}}

/* =====================================================================
   TEXT INPUTS & TEXT AREAS
   ===================================================================== */

.stTextInput > div > div,
.stTextArea > div > div {{
    background: #ffffff !important;
    border-radius: 8px !important;
}}

.stTextInput input,
.stTextArea textarea {{
    background: #ffffff !important;
    color: #111827 !important;
    border: 1px solid #d1d5db !important;
    border-radius: 8px !important;
    font-size: 14px !important;
    font-family: 'Inter', sans-serif !important;
    transition: border 0.2s ease, box-shadow 0.2s ease;
}}

.stTextInput input:focus,
.stTextArea textarea:focus {{
    border: 1px solid #166534 !important;
    box-shadow: 0 0 0 3px rgba(22, 101, 52, 0.1) !important;
    outline: none !important;
}}

.stTextInput label,
.stTextArea label {{
    color: #374151 !important;
    font-weight: 600 !important;
    font-size: 14px !important;
}}

/* =====================================================================
   SELECTBOX
   ===================================================================== */

.stSelectbox label {{
    color: #374151 !important;
    font-weight: 600 !important;
    font-size: 14px !important;
}}

.stSelectbox > div > div {{
    background: #ffffff !important;
    color: #111827 !important;
    border: 1px solid #d1d5db !important;
    border-radius: 8px !important;
}}

/* Dropdown options */
[data-baseweb="select"] [role="listbox"],
[data-baseweb="popover"] [role="listbox"] {{
    background: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 8px !important;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1) !important;
}}

[data-baseweb="select"] [role="option"],
[data-baseweb="popover"] [role="option"] {{
    background: #ffffff !important;
    color: #374151 !important;
}}

[data-baseweb="select"] [aria-selected="true"],
[data-baseweb="popover"] [aria-selected="true"] {{
    background: #f0fdf4 !important;
    color: #166534 !important;
    font-weight: 500 !important;
}}

/* =====================================================================
   BUTTONS
   ===================================================================== */

.stButton > button {{
    background: #166534 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 10px 24px !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 2px 4px rgba(22, 101, 52, 0.2) !important;
}}

.stButton > button:hover {{
    background: #14532D !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 6px rgba(22, 101, 52, 0.25) !important;
}}

.stButton > button * {{
    color: #ffffff !important;
}}

/* Download button */
[data-testid="stDownloadButton"] > button {{
    background: #1e293b !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}}

[data-testid="stDownloadButton"] > button:hover {{
    background: #0f172a !important;
}}

/* =====================================================================
   TABS
   ===================================================================== */

[data-testid="stTabs"] {{
    background: transparent !important;
}}

button[data-baseweb="tab"] {{
    font-size: 14px !important;
    font-weight: 600 !important;
    color: #6b7280 !important;
    padding: 12px 20px !important;
    background: transparent !important;
}}

button[data-baseweb="tab"][aria-selected="true"] {{
    color: #166534 !important;
    border-bottom: 2px solid #166534 !important;
}}

[data-testid="stTabsContent"] {{
    background: transparent !important;
    padding-top: 24px !important;
}}

/* =====================================================================
   SIDEBAR
   ===================================================================== */

section[data-testid="stSidebar"] {{
    background: #ffffff !important;
    border-right: 1px solid #e5e7eb !important;
}}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {{
    color: #111827 !important;
}}

section[data-testid="stSidebar"] .stButton > button {{
    background: #ffffff !important;
    color: #ef4444 !important;
    border: 1px solid #fca5a5 !important;
    box-shadow: none !important;
}}

section[data-testid="stSidebar"] .stButton > button:hover {{
    background: #fef2f2 !important;
    border-color: #ef4444 !important;
}}
section[data-testid="stSidebar"] .stButton > button * {{
    color: #ef4444 !important;
}}


/* =====================================================================
   EXPANDERS
   ===================================================================== */

div[data-testid="stExpander"] {{
    background: #ffffff !important;
    border-radius: 8px !important;
    border: 1px solid #e5e7eb !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.02) !important;
}}

div[data-testid="stExpander"] summary {{
    color: #111827 !important;
    font-weight: 600 !important;
    padding: 12px 16px !important;
}}

div[data-testid="stExpander"] summary * {{
    color: #111827 !important;
}}

/* =====================================================================
   ALERTS / INFO
   ===================================================================== */

div[data-testid="stAlert"] {{
    border-radius: 8px !important;
    border: none !important;
}}
/* Fix alert text color contrast */
div[data-testid="stAlert"] * {{
    color: #1f2937 !important;
}}

/* =====================================================================
   DATAFRAMES
   ===================================================================== */

div[data-testid="stDataFrame"] {{
    border-radius: 8px !important;
    border: 1px solid #e5e7eb !important;
    background: #ffffff !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}}

/* =====================================================================
   METRIC CARDS
   ===================================================================== */

div[data-testid="stMetric"] {{
    background: #ffffff !important;
    border-radius: 12px !important;
    padding: 20px !important;
    border: 1px solid #e5e7eb !important;
    border-left: 4px solid #166534 !important;
    box-shadow: 0 2px 4px rgba(0,0,0,0.04) !important;
}}

[data-testid="stMetricLabel"] * {{
    color: #6b7280 !important;
    font-size: 13px !important;
    font-weight: 500 !important;
}}

[data-testid="stMetricValue"] * {{
    color: #111827 !important;
    font-weight: 700 !important;
    font-size: 28px !important;
}}

/* =====================================================================
   FLOWCHART
   ===================================================================== */

.flow-chart {{
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    margin: 16px 0 24px;
}}

.flow-step {{
    display: flex;
    align-items: center;
}}

.flow-box {{
    background: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 8px;
    padding: 12px 24px;
    font-size: 14px;
    font-weight: 600;
    color: #1f2937 !important;
    min-width: 260px;
    text-align: center;
    box-shadow: 0 2px 4px rgba(0,0,0,0.02);
}}

.flow-arrow {{
    font-size: 18px;
    color: #9ca3af !important;
    margin: 4px 0 4px 24px;
}}

/* =====================================================================
   FOOTER
   ===================================================================== */

.footer {{
    text-align: center;
    color: #6b7280 !important;
    font-size: 13px;
    padding: 32px 20px;
    margin-top: 48px;
    border-top: 1px solid #e5e7eb;
}}

.footer * {{ color: #6b7280 !important; }}

/* =====================================================================
   SPINNER
   ===================================================================== */

div[data-testid="stSpinner"] > div {{
    border-top-color: #166534 !important;
}}

/* =====================================================================
   CODE BLOCKS
   ===================================================================== */

.stCode, code {{
    background: #f1f5f9 !important;
    color: #0f172a !important;
    border-radius: 6px !important;
    padding: 2px 6px !important;
}}

</style>
"""
'''

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content[:start_idx] + new_css + content[end_idx:])
