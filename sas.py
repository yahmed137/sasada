
import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import warnings

warnings.filterwarnings('ignore')

# ============================================
# Page Configuration
# ============================================
st.set_page_config(
    page_title="بولينجر باند - السوق السعودي",
    page_icon="🇸🇦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# Arabic Text Handling
# ============================================
plt.rcParams['font.family'] = 'Arial'
plt.rcParams['axes.unicode_minus'] = False

try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    def arabic(text):
        reshaped = arabic_reshaper.reshape(text)
        return get_display(reshaped)
except ImportError:
    def arabic(text):
        return text

# ============================================
# Saudi Stocks Dictionary
# ============================================
SAUDI_STOCKS = {
    '2222.SR': 'أرامكو السعودية',
    '1120.SR': 'الراجحي',
    '2010.SR': 'سابك',
    '1180.SR': 'الأهلي السعودي',
    '2350.SR': 'كيان السعودية',
    '1010.SR': 'الرياض',
    '2380.SR': 'بترورابغ',
    '7010.SR': 'STC الاتصالات',
    '2060.SR': 'معادن',
    '4013.SR': 'سمنت نجران',
    '2280.SR': 'المراعي',
    '4030.SR': 'البحري',
    '8010.SR': 'التعاونية',
    '1150.SR': 'بنك الإنماء',
    '4200.SR': 'الدريس',
}

PERIOD_OPTIONS = {
    'شهر واحد': '1mo',
    '3 أشهر': '3mo',
    '6 أشهر': '6mo',
    'سنة': '1y',
    'سنتين': '2y',
}


# ============================================
# Custom CSS
# ============================================
def apply_custom_css():
    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700&display=swap');

        .main {
            background-color: #0a0a1a;
        }

        .stApp {
            background-color: #0a0a1a;
        }

        h1, h2, h3, h4, h5, h6, p, span, div, label {
            font-family: 'Tajawal', Arial, sans-serif !important;
        }

        .main-header {
            text-align: center;
            padding: 20px;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
            border-radius: 15px;
            margin-bottom: 20px;
            border: 1px solid #4FC3F7;
        }

        .main-header h1 {
            color: #4FC3F7;
            font-size: 2.2em;
            margin-bottom: 5px;
        }

        .main-header p {
            color: #aaa;
            font-size: 1.1em;
        }

        .metric-card {
            background: linear-gradient(135deg, #1a1a2e, #16213e);
            border-radius: 12px;
            padding: 18px;
            text-align: center;
            border: 1px solid #333;
            margin: 5px 0;
            transition: transform 0.2s;
        }

        .metric-card:hover {
            transform: translateY(-3px);
            border-color: #4FC3F7;
        }

        .metric-card .value {
            font-size: 1.6em;
            font-weight: bold;
            margin: 5px 0;
        }

        .metric-card .label {
            color: #aaa;
            font-size: 0.9em;
        }

        .buy-signal {
            color: #00E676;
            border-color: #00E676;
        }

        .sell-signal {
            color: #FF1744;
            border-color: #FF1744;
        }

        .neutral-signal {
            color: #FFD740;
            border-color: #FFD740;
        }

        .analysis-box {
            background: linear-gradient(135deg, #1a1a2e, #0d1b2a);
            border-radius: 12px;
            padding: 20px;
            border-left: 4px solid #4FC3F7;
            margin: 10px 0;
            color: #e0e0e0;
        }

        .signal-badge {
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 0.9em;
            margin: 3px;
        }

        .signal-buy {
            background: rgba(0, 230, 118, 0.15);
            color: #00E676;
            border: 1px solid #00E676;
        }

        .signal-sell {
            background: rgba(255, 23, 68, 0.15);
            color: #FF1744;
            border: 1px solid #FF1744;
        }

        .signal-hold {
            background: rgba(255, 215, 64, 0.15);
            color: #FFD740;
            border: 1px solid #FFD740;
        }

        .stSidebar {
            background-color: #0d1b2a;
        }

        .stSidebar .stSelectbox label,
        .stSidebar .stSlider label,
        .stSidebar .stTextInput label {
            color: #4FC3F7 !important;
        }

        div[data-testid="stMetricValue"] {
            font-size: 1.4em;
        }

        .signals-table {
            width: 100%;
            border-collapse: collapse;
            margin: 10px 0;
        }

        .signals-table th {
            background: #16213e;
            color: #4FC3F7;
            padding: 10px;
            text-align: center;
            border: 1px solid #333;
        }

        .signals-table td {
            padding: 8px;
            text-align: center;
            border: 1px solid #333;
            color: #e0e0e0;
        }

        .squeeze-alert {
            background: linear-gradient(135deg, #1a1a2e, #2d1b69);
            border: 2px solid #CE93D8;
            border-radius: 12px;
            padding: 15px;
            text-align: center;
            animation: pulse 2s infinite;
        }

        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.7; }
        }
    </style>
    """, unsafe_allow_html=True)


apply_custom_css()


# ============================================
# Core Functions
# ============================================
@st.cache_data(ttl=300, show_spinner=False)
def get_stock_data(symbol, period='6mo'):
    """Fetch stock data from Yahoo Finance."""
    try:
        stock = yf.Ticker(symbol)
        df = stock.history(period=period)
        if df.empty:
            return None
        return df
    except Exception:
        return None


def calculate_bollinger_bands(df, period=20, std_dev=2):
    """Calculate Bollinger Bands indicators."""
    df = df.copy()
    df['SMA'] = df['Close'].rolling(window=period).mean()
    df['STD'] = df['Close'].rolling(window=period).std()
    df['Upper_Band'] = df['SMA'] + (std_dev * df['STD'])
    df['Lower_Band'] = df['SMA'] - (std_dev * df['STD'])
    df['Bandwidth'] = ((df['Upper_Band'] - df['Lower_Band']) / df['SMA']) * 100
    df['Percent_B'] = (df['Close'] - df['Lower_Band']) / (df['Upper_Band'] - df['Lower_Band'])
    return df


def detect_signals(df):
    """Detect buy and sell signals."""
    df = df.copy()
    df['Signal'] = 'HOLD'

    for i in range(1, len(df)):
        if pd.isna(df['Lower_Band'].iloc[i]):
            continue

        if (df['Close'].iloc[i - 1] <= df['Lower_Band'].iloc[i - 1] and
                df['Close'].iloc[i] > df['Lower_Band'].iloc[i]):
            df.iloc[i, df.columns.get_loc('Signal')] = 'BUY'

        elif df['Close'].iloc[i] <= df['Lower_Band'].iloc[i]:
            df.iloc[i, df.columns.get_loc('Signal')] = 'BUY_TOUCH'

        elif (df['Close'].iloc[i - 1] >= df['Upper_Band'].iloc[i - 1] and
              df['Close'].iloc[i] < df['Upper_Band'].iloc[i]):
            df.iloc[i, df.columns.get_loc('Signal')] = 'SELL'

        elif df['Close'].iloc[i] >= df['Upper_Band'].iloc[i]:
            df.iloc[i, df.columns.get_loc('Signal')] = 'SELL_TOUCH'

    return df


def plot_bollinger_chart(df_plot, symbol, stock_name, period=20, std_dev=2):
    """Create the professional Bollinger Band chart."""
    fig = plt.figure(figsize=(18, 14), facecolor='#0a0a1a')

    gs = fig.add_gridspec(4, 1, height_ratios=[3, 1, 0.8, 0.8], hspace=0.05)

    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1], sharex=ax1)
    ax3 = fig.add_subplot(gs[2], sharex=ax1)
    ax4 = fig.add_subplot(gs[3], sharex=ax1)

    for ax in [ax1, ax2, ax3, ax4]:
        ax.set_facecolor('#0a0a1a')
        ax.tick_params(colors='white', labelsize=9)
        for spine in ax.spines.values():
            spine.set_color('#333333')
        ax.grid(True, alpha=0.15, color='#444444', linestyle='--')

    dates = df_plot.index

    # ---- Main Chart ----
    ax1.fill_between(dates, df_plot['Upper_Band'], df_plot['Lower_Band'],
                     alpha=0.12, color='#4FC3F7', label='Bollinger Band Area')

    ax1.plot(dates, df_plot['Upper_Band'], color='#FF5252', linewidth=1.2,
             linestyle='--', alpha=0.8, label=f'Upper Band (+{std_dev}σ)')

    ax1.plot(dates, df_plot['SMA'], color='#FFD740', linewidth=1.5,
             alpha=0.9, label=f'SMA ({period})')

    ax1.plot(dates, df_plot['Lower_Band'], color='#69F0AE', linewidth=1.2,
             linestyle='--', alpha=0.8, label=f'Lower Band (-{std_dev}σ)')

    # Candlesticks
    colors_candle = []
    for i in range(len(df_plot)):
        if df_plot['Close'].iloc[i] >= df_plot['Open'].iloc[i]:
            colors_candle.append('#00E676')
        else:
            colors_candle.append('#FF1744')

    for i in range(len(df_plot)):
        ax1.plot([dates[i], dates[i]],
                 [df_plot['Low'].iloc[i], df_plot['High'].iloc[i]],
                 color=colors_candle[i], linewidth=0.8, alpha=0.7)

    width = 0.6
    for i in range(len(df_plot)):
        open_price = df_plot['Open'].iloc[i]
        close_price = df_plot['Close'].iloc[i]
        bottom = min(open_price, close_price)
        height = abs(close_price - open_price)
        if height == 0:
            height = 0.01
        rect = plt.Rectangle(
            (mdates.date2num(dates[i]) - width / 2, bottom),
            width, height,
            facecolor=colors_candle[i],
            edgecolor=colors_candle[i],
            alpha=0.9, linewidth=0.5
        )
        ax1.add_patch(rect)

    ax1.xaxis_date()

    # Signals
    buy_signals = df_plot[df_plot['Signal'] == 'BUY']
    sell_signals = df_plot[df_plot['Signal'] == 'SELL']
    buy_touch = df_plot[df_plot['Signal'] == 'BUY_TOUCH']
    sell_touch = df_plot[df_plot['Signal'] == 'SELL_TOUCH']

    if not buy_signals.empty:
        ax1.scatter(buy_signals.index, buy_signals['Low'] * 0.998,
                    marker='^', color='#00E676', s=120, zorder=5,
                    edgecolors='white', linewidth=0.5, label='Buy Signal')

    if not sell_signals.empty:
        ax1.scatter(sell_signals.index, sell_signals['High'] * 1.002,
                    marker='v', color='#FF1744', s=120, zorder=5,
                    edgecolors='white', linewidth=0.5, label='Sell Signal')

    if not buy_touch.empty:
        ax1.scatter(buy_touch.index, buy_touch['Low'] * 0.998,
                    marker='^', color='#76FF03', s=60, zorder=4, alpha=0.6)

    if not sell_touch.empty:
        ax1.scatter(sell_touch.index, sell_touch['High'] * 1.002,
                    marker='v', color='#FF6E40', s=60, zorder=4, alpha=0.6)

    title = f'{arabic(stock_name)} ({symbol})\n{arabic("مؤشر بولينجر باند")}'
    ax1.set_title(title, fontsize=16, color='white', fontweight='bold', pad=15)

    last_price = df_plot['Close'].iloc[-1]
    last_upper = df_plot['Upper_Band'].iloc[-1]
    last_lower = df_plot['Lower_Band'].iloc[-1]
    last_sma = df_plot['SMA'].iloc[-1]

    ax1.axhline(y=last_price, color='#FFFFFF', linestyle=':', alpha=0.3, linewidth=0.5)

    info_text = (
        f'Price: {last_price:.2f}\n'
        f'SMA{period}: {last_sma:.2f}\n'
        f'Upper: {last_upper:.2f}\n'
        f'Lower: {last_lower:.2f}'
    )

    ax1.text(0.02, 0.97, info_text, transform=ax1.transAxes,
             fontsize=10, verticalalignment='top',
             bbox=dict(boxstyle='round,pad=0.5', facecolor='#1a1a2e',
                       edgecolor='#4FC3F7', alpha=0.9),
             color='white', fontfamily='monospace')

    percent_b = df_plot['Percent_B'].iloc[-1]
    if percent_b >= 1:
        position = arabic("فوق الباند العلوي ⚠️ تشبع شرائي")
        pos_color = '#FF1744'
    elif percent_b <= 0:
        position = arabic("تحت الباند السفلي ⚠️ تشبع بيعي")
        pos_color = '#00E676'
    elif percent_b > 0.8:
        position = arabic("قريب من الباند العلوي ↗️")
        pos_color = '#FF8A65'
    elif percent_b < 0.2:
        position = arabic("قريب من الباند السفلي ↘️")
        pos_color = '#69F0AE'
    else:
        position = arabic("في المنطقة الوسطى ↔️")
        pos_color = '#FFD740'

    ax1.text(0.98, 0.97, f'%B: {percent_b:.2f}\n{position}',
             transform=ax1.transAxes,
             fontsize=10, verticalalignment='top', horizontalalignment='right',
             bbox=dict(boxstyle='round,pad=0.5', facecolor='#1a1a2e',
                       edgecolor=pos_color, alpha=0.9),
             color=pos_color, fontweight='bold')

    ax1.legend(loc='upper center', ncol=5, fontsize=8,
               facecolor='#1a1a2e', edgecolor='#333333',
               labelcolor='white', framealpha=0.9)

    ax1.set_ylabel(arabic('السعر (ريال)'), color='white', fontsize=11)

    # ---- Volume ----
    volume_colors = [
        '#00E676' if df_plot['Close'].iloc[i] >= df_plot['Open'].iloc[i]
        else '#FF1744'
        for i in range(len(df_plot))
    ]
    ax2.bar(dates, df_plot['Volume'], color=volume_colors, alpha=0.6, width=0.8)
    vol_ma = df_plot['Volume'].rolling(20).mean()
    ax2.plot(dates, vol_ma, color='#FFD740', linewidth=1, alpha=0.8)
    ax2.set_ylabel(arabic('الحجم'), color='white', fontsize=10)
    ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x / 1e6:.1f}M'))

    # ---- %B ----
    ax3.plot(dates, df_plot['Percent_B'], color='#4FC3F7', linewidth=1.2)
    ax3.axhline(y=1, color='#FF5252', linestyle='--', alpha=0.5, linewidth=0.8)
    ax3.axhline(y=0.5, color='#FFD740', linestyle='--', alpha=0.3, linewidth=0.8)
    ax3.axhline(y=0, color='#69F0AE', linestyle='--', alpha=0.5, linewidth=0.8)

    ax3.fill_between(dates, df_plot['Percent_B'], 1,
                     where=df_plot['Percent_B'] > 1, alpha=0.3, color='#FF5252')
    ax3.fill_between(dates, df_plot['Percent_B'], 0,
                     where=df_plot['Percent_B'] < 0, alpha=0.3, color='#69F0AE')

    ax3.set_ylabel('%B', color='white', fontsize=10)
    ax3.set_ylim(-0.5, 1.5)

    # ---- Bandwidth ----
    ax4.plot(dates, df_plot['Bandwidth'], color='#CE93D8', linewidth=1.2)
    ax4.fill_between(dates, df_plot['Bandwidth'], alpha=0.2, color='#CE93D8')
    bw_mean = df_plot['Bandwidth'].mean()
    ax4.axhline(y=bw_mean, color='#FFD740', linestyle='--', alpha=0.5, linewidth=0.8)
    ax4.set_ylabel('BW%', color='white', fontsize=10)
    ax4.set_xlabel(arabic('التاريخ'), color='white', fontsize=11)

    ax4.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    ax4.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
    plt.setp(ax4.xaxis.get_majorticklabels(), rotation=45, ha='right')

    plt.setp(ax1.get_xticklabels(), visible=False)
    plt.setp(ax2.get_xticklabels(), visible=False)
    plt.setp(ax3.get_xticklabels(), visible=False)

    plt.tight_layout()
    return fig


# ============================================
# Sidebar
# ============================================
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding:15px;">
        <h2 style="color:#4FC3F7;">🇸🇦 بولينجر باند</h2>
        <p style="color:#aaa;">السوق السعودي (تداول)</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Stock selection
    st.markdown("### 📈 اختيار السهم")

    selection_mode = st.radio(
        "طريقة الاختيار",
        ["من القائمة", "إدخال يدوي"],
        horizontal=True,
        label_visibility="collapsed"
    )

    if selection_mode == "من القائمة":
        display_options = {f"{name} ({symbol})": symbol for symbol, name in SAUDI_STOCKS.items()}
        selected_display = st.selectbox(
            "اختر السهم",
            list(display_options.keys()),
            index=0
        )
        symbol = display_options[selected_display]
        stock_name = SAUDI_STOCKS[symbol]
    else:
        symbol = st.text_input("رمز السهم", value="2222.SR", placeholder="مثال: 2222.SR")
        if not symbol.endswith('.SR'):
            symbol += '.SR'
        stock_name = st.text_input("اسم السهم", value="أرامكو السعودية")
        if not stock_name:
            stock_name = symbol

    st.markdown("---")

    # Period selection
    st.markdown("### 📅 الفترة الزمنية")
    selected_period_label = st.selectbox(
        "اختر الفترة",
        list(PERIOD_OPTIONS.keys()),
        index=2
    )
    period = PERIOD_OPTIONS[selected_period_label]

    st.markdown("---")

    # Bollinger settings
    st.markdown("### ⚙️ إعدادات بولينجر")
    bb_period = st.slider("فترة المتوسط المتحرك", 5, 50, 20, 1)
    bb_std = st.slider("الانحراف المعياري", 1.0, 3.0, 2.0, 0.1)

    st.markdown("---")

    # Multi-stock analysis
    st.markdown("### 🔄 تحليل متعدد")
    if st.button("📊 تحليل أهم 5 أسهم", use_container_width=True):
        st.session_state['multi_analysis'] = True
    else:
        if 'multi_analysis' not in st.session_state:
            st.session_state['multi_analysis'] = False

    st.markdown("---")
    st.markdown("""
    <div style="text-align:center; color:#666; font-size:0.8em;">
        <p>تم التطوير بواسطة Python</p>
        <p>البيانات من Yahoo Finance</p>
    </div>
    """, unsafe_allow_html=True)


# ============================================
# Main Content
# ============================================

# Header
st.markdown("""
<div class="main-header">
    <h1>📊 مؤشر بولينجر باند</h1>
    <p>تحليل فني احترافي للسوق السعودي (تداول)</p>
</div>
""", unsafe_allow_html=True)

# ============================================
# Multi-Stock Analysis
# ============================================
if st.session_state.get('multi_analysis', False):
    st.markdown("## 📊 تحليل أهم 5 أسهم سعودية")

    top_stocks = [
        ('2222.SR', 'أرامكو السعودية'),
        ('1120.SR', 'الراجحي'),
        ('2010.SR', 'سابك'),
        ('7010.SR', 'STC الاتصالات'),
        ('1180.SR', 'الأهلي السعودي'),
    ]

    progress_bar = st.progress(0)
    status_text = st.empty()

    for idx, (sym, nm) in enumerate(top_stocks):
        status_text.text(f"⏳ جاري تحليل {nm}...")
        progress_bar.progress((idx + 1) / len(top_stocks))

        df = get_stock_data(sym, period)
        if df is not None and not df.empty:
            df = calculate_bollinger_bands(df, bb_period, bb_std)
            df = detect_signals(df)
            df_clean = df.dropna(subset=['SMA', 'Upper_Band', 'Lower_Band']).copy()

            if not df_clean.empty:
                last = df_clean.iloc[-1]
                pb = last['Percent_B']

                if pb >= 1:
                    signal_class = "signal-sell"
                    signal_text = "تشبع شرائي"
                elif pb <= 0:
                    signal_class = "signal-buy"
                    signal_text = "تشبع بيعي"
                elif pb > 0.8:
                    signal_class = "signal-sell"
                    signal_text = "قرب المقاومة"
                elif pb < 0.2:
                    signal_class = "signal-buy"
                    signal_text = "قرب الدعم"
                else:
                    signal_class = "signal-hold"
                    signal_text = "محايد"

                with st.expander(f"📈 {nm} ({sym}) - {signal_text}", expanded=False):
                    col1, col2, col3, col4, col5 = st.columns(5)
                    col1.metric("السعر", f"{last['Close']:.2f}")
                    col2.metric("SMA", f"{last['SMA']:.2f}")
                    col3.metric("العلوي", f"{last['Upper_Band']:.2f}")
                    col4.metric("السفلي", f"{last['Lower_Band']:.2f}")
                    col5.metric("%B", f"{pb:.2f}")

                    fig = plot_bollinger_chart(df_clean, sym, nm, bb_period, bb_std)
                    st.pyplot(fig)
                    plt.close(fig)
        else:
            st.warning(f"❌ فشل في جلب بيانات {nm}")

    progress_bar.empty()
    status_text.empty()
    st.success("✅ تم الانتهاء من التحليل المتعدد!")

    if st.button("🔙 العودة للتحليل الفردي"):
        st.session_state['multi_analysis'] = False
        st.rerun()

# ============================================
# Single Stock Analysis
# ============================================
else:
    # Loading data
    with st.spinner(f"⏳ جاري تحميل بيانات {stock_name}..."):
        df = get_stock_data(symbol, period)

    if df is None or df.empty:
        st.error(f"❌ لا توجد بيانات للسهم {symbol}")
        st.info("💡 تأكد من صحة رمز السهم وأنه مدرج في السوق السعودي")
        st.stop()

    st.success(f"✅ تم تحميل {len(df)} يوم تداول لسهم {stock_name}")

    # Calculate indicators
    df = calculate_bollinger_bands(df, bb_period, bb_std)
    df = detect_signals(df)
    df_plot = df.dropna(subset=['SMA', 'Upper_Band', 'Lower_Band']).copy()

    if df_plot.empty:
        st.error("❌ لا توجد بيانات كافية لحساب بولينجر باند")
        st.stop()

    last = df_plot.iloc[-1]
    pb = last['Percent_B']
    bw = last['Bandwidth']
    bw_mean = df_plot['Bandwidth'].mean()

    # ---- Key Metrics ----
    st.markdown(f"## 📊 {stock_name} ({symbol})")

    col1, col2, col3, col4, col5, col6 = st.columns(6)

    # Price change
    if len(df_plot) >= 2:
        price_change = last['Close'] - df_plot['Close'].iloc[-2]
        price_change_pct = (price_change / df_plot['Close'].iloc[-2]) * 100
    else:
        price_change = 0
        price_change_pct = 0

    col1.metric("💰 السعر الحالي", f"{last['Close']:.2f}",
                f"{price_change:+.2f} ({price_change_pct:+.1f}%)")

    col2.metric("🔵 الباند العلوي", f"{last['Upper_Band']:.2f}")
    col3.metric("🟡 المتوسط SMA", f"{last['SMA']:.2f}")
    col4.metric("🟢 الباند السفلي", f"{last['Lower_Band']:.2f}")
    col5.metric("📐 %B", f"{pb:.3f}")
    col6.metric("📏 عرض الباند", f"{bw:.2f}%")

    # ---- Position Analysis ----
    st.markdown("---")

    col_left, col_right = st.columns([2, 1])

    with col_left:
        # Main Chart
        st.markdown("### 📈 الرسم البياني")
        fig = plot_bollinger_chart(df_plot, symbol, stock_name, bb_period, bb_std)
        st.pyplot(fig)
        plt.close(fig)

    with col_right:
        # Analysis Panel
        st.markdown("### 🔍 التحليل الفني")

        # Current Position
        if pb >= 1:
            pos_emoji = "🔴"
            pos_text = "فوق الباند العلوي - تشبع شرائي قوي!"
            pos_detail = "احتمال تصحيح هبوطي قريب"
            pos_type = "sell"
        elif pb > 0.8:
            pos_emoji = "🟠"
            pos_text = "قريب من الباند العلوي - منطقة مقاومة"
            pos_detail = "يفضل الحذر من الشراء"
            pos_type = "sell"
        elif pb <= 0:
            pos_emoji = "🟢"
            pos_text = "تحت الباند السفلي - تشبع بيعي قوي!"
            pos_detail = "احتمال ارتداد صعودي قريب"
            pos_type = "buy"
        elif pb < 0.2:
            pos_emoji = "🔵"
            pos_text = "قريب من الباند السفلي - منطقة دعم"
            pos_detail = "فرصة شراء محتملة"
            pos_type = "buy"
        else:
            pos_emoji = "⚪"
            pos_text = "في المنطقة الوسطى - اتجاه محايد"
            pos_detail = "انتظار إشارة واضحة"
            pos_type = "neutral"

        signal_class = f"signal-{pos_type}"
        st.markdown(f"""
        <div class="analysis-box">
            <h4>{pos_emoji} موقع السعر</h4>
            <p style="font-size:1.1em; font-weight:bold;">{pos_text}</p>
            <p style="color:#aaa;">💡 {pos_detail}</p>
            <span class="signal-badge {signal_class}">%B = {pb:.3f}</span>
        </div>
        """, unsafe_allow_html=True)

        # Squeeze Detection
        if bw < bw_mean * 0.6:
            st.markdown("""
            <div class="squeeze-alert">
                <h4>🔻 تنبيه: Bollinger Squeeze!</h4>
                <p>الباند ضيق جداً - توقع حركة سعرية قوية قريبة!</p>
            </div>
            """, unsafe_allow_html=True)
        elif bw > bw_mean * 1.5:
            st.markdown(f"""
            <div class="analysis-box" style="border-left-color: #FF5252;">
                <h4>🔺 تقلبات عالية</h4>
                <p>عرض الباند: {bw:.2f}% (المتوسط: {bw_mean:.2f}%)</p>
            </div>
            """, unsafe_allow_html=True)

        # Distance from bands
        dist_upper = ((last['Upper_Band'] - last['Close']) / last['Close']) * 100
        dist_lower = ((last['Close'] - last['Lower_Band']) / last['Close']) * 100

        st.markdown(f"""
        <div class="analysis-box" style="border-left-color: #CE93D8;">
            <h4>📏 المسافات</h4>
            <p>من الباند العلوي: <strong style="color:#FF5252;">{dist_upper:.2f}%</strong></p>
            <p>من الباند السفلي: <strong style="color:#69F0AE;">{dist_lower:.2f}%</strong></p>
            <p>من المتوسط: <strong style="color:#FFD740;">
                {((last['Close'] - last['SMA']) / last['SMA'] * 100):+.2f}%
            </strong></p>
        </div>
        """, unsafe_allow_html=True)

    # ---- Recent Signals ----
    st.markdown("---")
    st.markdown("### 📌 إشارات التداول الأخيرة")

    recent_buys = df_plot[df_plot['Signal'].isin(['BUY'])].tail(10)
    recent_sells = df_plot[df_plot['Signal'].isin(['SELL'])].tail(10)
    recent_all = df_plot[df_plot['Signal'].isin(['BUY', 'SELL', 'BUY_TOUCH', 'SELL_TOUCH'])].tail(15)

    if not recent_all.empty:
        col_s1, col_s2 = st.columns(2)

        with col_s1:
            st.markdown("#### 🟢 إشارات الشراء")
            buy_all = df_plot[df_plot['Signal'].isin(['BUY', 'BUY_TOUCH'])].tail(10)
            if not buy_all.empty:
                for idx, row in buy_all.iterrows():
                    signal_type = "شراء قوي ✅" if row['Signal'] == 'BUY' else "لمس الدعم 🔵"
                    st.markdown(f"""
                    <div style="background:#0d2818; padding:8px 12px; border-radius:8px;
                         margin:4px 0; border-left:3px solid #00E676;">
                        <span style="color:#69F0AE;">{idx.strftime('%Y-%m-%d')}</span> |
                        <span style="color:#00E676; font-weight:bold;">{signal_type}</span> |
                        <span style="color:white;">السعر: {row['Close']:.2f}</span>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("لا توجد إشارات شراء حديثة")

        with col_s2:
            st.markdown("#### 🔴 إشارات البيع")
            sell_all = df_plot[df_plot['Signal'].isin(['SELL', 'SELL_TOUCH'])].tail(10)
            if not sell_all.empty:
                for idx, row in sell_all.iterrows():
                    signal_type = "بيع قوي ⛔" if row['Signal'] == 'SELL' else "لمس المقاومة 🟠"
                    st.markdown(f"""
                    <div style="background:#280d0d; padding:8px 12px; border-radius:8px;
                         margin:4px 0; border-left:3px solid #FF1744;">
                        <span style="color:#FF8A80;">{idx.strftime('%Y-%m-%d')}</span> |
                        <span style="color:#FF1744; font-weight:bold;">{signal_type}</span> |
                        <span style="color:white;">السعر: {row['Close']:.2f}</span>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("لا توجد إشارات بيع حديثة")
    else:
        st.info("📭 لا توجد إشارات تداول في الفترة المحددة")

    # ---- Data Table ----
    st.markdown("---")

    with st.expander("📋 عرض البيانات التفصيلية", expanded=False):
        display_df = df_plot[['Open', 'High', 'Low', 'Close', 'Volume',
                              'SMA', 'Upper_Band', 'Lower_Band',
                              'Bandwidth', 'Percent_B', 'Signal']].copy()
        display_df.columns = [
            'الافتتاح', 'الأعلى', 'الأدنى', 'الإغلاق', 'الحجم',
            'المتوسط', 'الباند العلوي', 'الباند السفلي',
            'عرض الباند%', '%B', 'الإشارة'
        ]

        # Format numeric columns
        numeric_cols = ['الافتتاح', 'الأعلى', 'الأدنى', 'الإغلاق',
                        'المتوسط', 'الباند العلوي', 'الباند السفلي']
        for c in numeric_cols:
            display_df[c] = display_df[c].round(2)
        display_df['عرض الباند%'] = display_df['عرض الباند%'].round(2)
        display_df['%B'] = display_df['%B'].round(4)

        st.dataframe(
            display_df.sort_index(ascending=False),
            use_container_width=True,
            height=400
        )

        # Download button
        csv = display_df.to_csv(index=True)
        st.download_button(
            label="📥 تحميل البيانات CSV",
            data=csv,
            file_name=f"bollinger_{symbol.replace('.SR', '')}.csv",
            mime="text/csv",
            use_container_width=True
        )

    # ---- Statistics Summary ----
    st.markdown("---")
    st.markdown("### 📊 ملخص إحصائي")

    col_st1, col_st2, col_st3, col_st4 = st.columns(4)

    with col_st1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">📈 أعلى سعر في الفترة</div>
            <div class="value" style="color:#00E676;">{df_plot['High'].max():.2f}</div>
        </div>
        """, unsafe_allow_html=True)

    with col_st2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">📉 أدنى سعر في الفترة</div>
            <div class="value" style="color:#FF1744;">{df_plot['Low'].min():.2f}</div>
        </div>
        """, unsafe_allow_html=True)

    with col_st3:
        avg_volume = df_plot['Volume'].mean()
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">📊 متوسط حجم التداول</div>
            <div class="value" style="color:#4FC3F7;">{avg_volume / 1e6:.1f}M</div>
        </div>
        """, unsafe_allow_html=True)

    with col_st4:
        volatility = df_plot['Close'].pct_change().std() * np.sqrt(252) * 100
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">📐 التقلب السنوي</div>
            <div class="value" style="color:#CE93D8;">{volatility:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)

# ---- Footer ----
st.markdown("---")
st.markdown("""
<div style="text-align:center; color:#555; padding:20px;">
    <p>⚠️ هذا التطبيق للأغراض التعليمية فقط ولا يُعد نصيحة استثمارية</p>
    <p>البيانات مقدمة من Yahoo Finance وقد تكون متأخرة</p>
    <p style="color:#4FC3F7;">🇸🇦 مؤشر بولينجر باند - السوق السعودي</p>
</div>
""", unsafe_allow_html=True)
