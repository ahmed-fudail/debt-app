import streamlit as st
import pandas as pd
from datetime import datetime
import uuid
import re

# ==========================================
# 1. إعدادات الصفحة والتنسيق العام
# ==========================================
st.set_page_config(page_title="دفتر ديون الزبائن الإلكتروني", page_icon="📒", layout="centered")

# CSS مخصص للحفاظ على شكل نظيف، وتوجيه من اليمين لليسار، وحل مشكلة بعض الهوامش
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Cairo', sans-serif;
        direction: rtl;
        text-align: right;
    }
    
    /* تنسيق العنوان الرئيسي */
    .main-title {
        text-align: center;
        color: #2c3e50;
        font-weight: 800;
        margin-bottom: 2rem;
    }
    
    /* تنسيق الأزرار */
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        font-weight: bold;
        transition: all 0.3s;
    }
    
    /* زر الإضافة */
    div[data-testid="stForm"] .stButton>button {
        background-color: #f8f9fa;
        color: #4f46e5;
        border: 1px solid #e5e7eb;
    }
    div[data-testid="stForm"] .stButton>button:hover {
        background-color: #e0e7ff;
        border-color: #c7d2fe;
    }
    
    /* زر السداد */
    .btn-pay>button {
        background-color: #10b981 !important;
        color: white !important;
    }
    
    /* نصوص الرصيد */
    .debt-text { color: #dc2626; font-weight: bold; font-size: 1.2rem; }
    .credit-text { color: #059669; font-weight: bold; font-size: 1.2rem; }
    
    /* إخفاء العلامة المائية لـ Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. إدارة البيانات (مؤقتاً في ملف CSV للحفاظ على الحالة)
# ==========================================
# ملاحظة: هذا الملف سيُستبدل بـ Google Sheets عند الرفع النهائي
DATA_FILE = "debts_data.csv"

def load_data():
    try:
        return pd.read_csv(DATA_FILE)
    except FileNotFoundError:
        # إذا لم يكن الملف موجوداً، ننشئ Dataframe فارغ بالأعمدة المطلوبة
        return pd.DataFrame(columns=["id", "date", "customer", "amount", "type", "method", "notes"])

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

# دالة لحساب العمليات الرياضية داخل النص (مثل 10+5)
def evaluate_math(expression):
    if not expression:
        return 0.0
    try:
        # السماح فقط بالأرقام والعمليات الحسابية الأساسية للحماية
        if re.match(r'^[0-9\+\-\*\/\.\s]+$', str(expression)):
            return float(eval(str(expression)))
        return 0.0
    except:
        return 0.0

# تحميل البيانات عند بدء التشغيل
if 'db' not in st.session_state:
    st.session_state.db = load_data()

# ==========================================
# 3. واجهة المستخدم
# ==========================================

st.markdown("<h1 class='main-title'>📒 دفتر ديون الزبائن الإلكتروني</h1>", unsafe_allow_html=True)

# إنشاء التبويبات
tab1, tab2, tab3 = st.tabs(["📝 تسجيل دين", "💰 تفاصيل وسداد", "📈 الإحصائيات"])

# ---------------------------------------------------------
# التبويب الأول: تسجيل دين جديد
# ---------------------------------------------------------
with tab1:
    st.subheader("إضافة دين جديد")
    
    with st.form("add_debt_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            # قائمة الزبائن (فرز أبجدي، مع خيار لزبون جديد)
            existing_customers = sorted(st.session_state.db["customer"].dropna().unique().tolist()) if not st.session_state.db.empty else []
            selected_customer = st.selectbox("اختر الزبون (أو اختر زبون جديد)", ["+ زبون جديد"] + existing_customers)
            
            if selected_customer == "+ زبون جديد":
                new_customer = st.text_input("اكتب اسم الزبون الجديد", placeholder="أدخل اسم الزبون...")
                final_customer = new_customer.strip()
            else:
                final_customer = selected_customer

        with col2:
            # حقل نصي بدلاً من رقمي لتجنب ظهور 0.00، ويدعم الجمع
            amount_str = st.text_input("القيمة (د.ل)", placeholder="مثال: 100 أو 50+20")
            
        notes = st.text_input("البيان / ملاحظات", placeholder="مثال: مشتريات بضاعة...")
        
        submitted = st.form_submit_button("➕ إضافة للدفتر")
        
        if submitted:
            calculated_amount = evaluate_math(amount_str)
            
            if not final_customer:
                st.error("⚠️ الرجاء إدخال اسم الزبون.")
            elif calculated_amount <= 0:
                st.error("⚠️ الرجاء إدخال قيمة صحيحة وموجبة.")
            else:
                new_transaction = {
                    "id": str(uuid.uuid4()),
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "customer": final_customer,
                    "amount": calculated_amount,
                    "type": "debt",
                    "method": "N/A",
                    "notes": notes if notes else "تسجيل دين"
                }
                
                # إضافة الحركة الجديدة
                st.session_state.db = pd.concat([st.session_state.db, pd.DataFrame([new_transaction])], ignore_allow_html=True)
                save_data(st.session_state.db)
                
                st.success(f"✅ تم تسجيل دين بقيمة {calculated_amount} د.ل على الزبون '{final_customer}' بنجاح.")
                # لإجبار الشاشة على التحديث وعرض الحركة الجديدة في الجدول أدناه
                st.rerun()

    st.markdown("---")
    st.subheader("آخر 5 حركات مسجلة")
    if not st.session_state.db.empty:
        # عرض آخر 5 حركات بترتيب عكسي (الأحدث أولاً)
        recent_df = st.session_state.db.tail(5).iloc[::-1][["date", "customer", "amount", "type", "notes"]]
        st.dataframe(recent_df, use_container_width=True, hide_index=True)
    else:
        st.info("لا توجد حركات مسجلة بعد.")


# ---------------------------------------------------------
# التبويب الثاني: تفاصيل وسداد
# ---------------------------------------------------------
with tab2:
    st.subheader("البحث عن زبون للسداد")
    
    if not st.session_state.db.empty:
        existing_customers = sorted(st.session_state.db["customer"].dropna().unique().tolist())
        search_query = st.selectbox("ابحث عن الزبون לעرض تفاصيله...", options=[""] + existing_customers)
        
        if search_query:
            # تصفية البيانات للزبون المحدد
            cust_df = st.session_state.db[st.session_state.db["customer"] == search_query]
            
            # حساب الإجمالي
            total_debt = cust_df[cust_df["type"] == "debt"]["amount"].sum()
            total_paid = cust_df[cust_df["type"] == "payment"]["amount"].sum()
            balance = total_debt - total_paid
            
            st.markdown("---")
            col_name, col_bal = st.columns(2)
            col_name.markdown(f"### 👤 {search_query}")
            
            if balance > 0:
                col_bal.markdown(f"<div class='debt-text' style='text-align: left;'>إجمالي الدين: {balance:.2f} د.ل</div>", unsafe_allow_html=True)
            elif balance < 0:
                col_bal.markdown(f"<div class='credit-text' style='text-align: left;'>رصيد الزبون (فائض): {abs(balance):.2f} د.ل</div>", unsafe_allow_html=True)
            else:
                col_bal.markdown(f"<div class='credit-text' style='text-align: left;'>الرصيد مُسدد بالكامل (0.00)</div>", unsafe_allow_html=True)

            # نموذج السداد
            st.markdown("#### إجراء عملية سداد")
            with st.form("payment_form", clear_on_submit=True):
                p_col1, p_col2 = st.columns(2)
                with p_col1:
                    pay_amt_str = st.text_input("قيمة السداد (د.ل)", placeholder="مثال: 50")
                with p_col2:
                    pay_method = st.selectbox("طريقة الدفع", ["نقداً", "موبي كاش", "مصرفي باي"])
                
                pay_notes = st.text_input("ملاحظات (اختياري)")
                
                # إضافة كلاس CSS مخصص لزر السداد
                st.markdown('<div class="btn-pay">', unsafe_allow_html=True)
                pay_submit = st.form_submit_button("✅ تأكيد السداد")
                st.markdown('</div>', unsafe_allow_html=True)
                
                if pay_submit:
                    calc_pay_amt = evaluate_math(pay_amt_str)
                    if calc_pay_amt <= 0:
                        st.error("⚠️ الرجاء إدخال قيمة سداد صحيحة.")
                    else:
                        new_payment = {
                            "id": str(uuid.uuid4()),
                            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "customer": search_query,
                            "amount": calc_pay_amt,
                            "type": "payment",
                            "method": pay_method,
                            "notes": pay_notes if pay_notes else f"سداد عبر {pay_method}"
                        }
                        st.session_state.db = pd.concat([st.session_state.db, pd.DataFrame([new_payment])], ignore_allow_html=True)
                        save_data(st.session_state.db)
                        st.success(f"تم تسجيل سداد بقيمة {calc_pay_amt} د.ل بنجاح.")
                        st.rerun()
            
            # عرض التفاصيل
            with st.expander("عرض السجل التفصيلي لهذا الزبون"):
                display_df = cust_df[["date", "type", "method", "amount", "notes"]].copy()
                # تغيير تسميات النوع للعرض
                display_df["type"] = display_df["type"].map({"debt": "دين", "payment": "سداد"})
                st.dataframe(display_df, use_container_width=True, hide_index=True)

    else:
        st.info("الدفتر فارغ حالياً. قم بتسجيل زبون جديد من تبويب 'تسجيل دين'.")


# ---------------------------------------------------------
# التبويب الثالث: الإحصائيات
# ---------------------------------------------------------
with tab3:
    st.subheader("إحصائيات الدفتر الكلية")
    
    if not st.session_state.db.empty:
        df = st.session_state.db
        
        total_debt_issued = df[df["type"] == "debt"]["amount"].sum()
        total_cash_paid = df[(df["type"] == "payment") & (df["method"] == "نقداً")]["amount"].sum()
        total_elec_paid = df[(df["type"] == "payment") & (df["method"].isin(["موبي كاش", "مصرفي باي"]))]["amount"].sum()
        
        total_paid_overall = total_cash_paid + total_elec_paid
        remaining_debt = total_debt_issued - total_paid_overall
        
        col1, col2 = st.columns(2)
        col1.metric("إجمالي الدين العام (المسجل)", f"{total_debt_issued:.2f} د.ل")
        # منع ظهور الدين المتبقي بالسالب في الإحصائيات العامة
        col2.metric("الديون المتبقية (قيد التحصيل)", f"{max(0, remaining_debt):.2f} د.ل")
        
        st.markdown("---")
        col3, col4 = st.columns(2)
        col3.metric("إجمالي السداد (نقداً)", f"{total_cash_paid:.2f} د.ل")
        col4.metric("إجمالي السداد (إلكتروني)", f"{total_elec_paid:.2f} د.ل")
        
    else:
        st.info("لا توجد حركات لعرض الإحصائيات.")
