import streamlit as st
import pandas as pd
from datetime import datetime
import uuid
import gspread
from google.oauth2.service_account import Credentials

# 1. إعدادات الصفحة
st.set_page_config(page_title="دفتر ديون الزبائن", layout="centered", page_icon="📒")

# 2. تنسيق CSS مخصص للغة العربية والشكل الجمالي
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Cairo', sans-serif; direction: rtl; text-align: right; }
    .stButton>button { width: 100%; border-radius: 8px; font-weight: bold; background-color: #4f46e5; color: white; }
    .stButton>button:hover { background-color: #4338ca; }
    .metric-card { background: #f3f4f6; padding: 15px; border-radius: 10px; border-right: 4px solid #4f46e5; }
    .success-text { color: #10b981; font-weight: bold; }
    .danger-text { color: #ef4444; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

# 3. الاتصال بقاعدة البيانات (جداول جوجل)
@st.cache_resource
def get_google_sheet():
    # جلب المفاتيح السرية من إعدادات Streamlit
    creds_dict = st.secrets["gcp_service_account"]
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
    client = gspread.authorize(creds)
    # اسم جدول جوجل (تأكد أن اسمه مطابق تماماً)
    sheet = client.open("دفتر الديون").sheet1
    return sheet

sheet = get_google_sheet()

# جلب البيانات الحالية وتحويلها إلى DataFrame لتسهيل البحث والفلترة
def get_data():
    records = sheet.get_all_records()
    if not records:
        return pd.DataFrame(columns=["id", "customer", "amount", "type", "method", "notes", "date"])
    return pd.DataFrame(records)

df = get_data()

# 4. بناء واجهة المستخدم
st.markdown("<h1 style='text-align: center; color: #1f2937;'>📒 دفتر ديون الزبائن الإلكتروني</h1>", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["📝 تسجيل دين", "💰 تفاصيل وسداد", "📈 الإحصائيات"])

# ----------------- التبويب الأول -----------------
with tab1:
    st.markdown("### إضافة دين جديد")
    with st.form("debt_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        # قائمة الزبائن الحاليين للبحث السريع
        existing_customers = sorted(df["customer"].unique().tolist()) if not df.empty else []
        
        with col1:
            selected_customer = st.selectbox("اختر الزبون (أو اختر زبون جديد)", ["+ زبون جديد"] + existing_customers)
            if selected_customer == "+ زبون جديد":
                new_customer = st.text_input("اكتب اسم الزبون الجديد")
                final_customer = new_customer
            else:
                final_customer = selected_customer
                
        with col2:
            amount = st.number_input("القيمة (د.ل)", min_value=0.0, step=1.0)
            
        notes = st.text_input("البيان / ملاحظات")
        
        submitted = st.form_submit_button("➕ إضافة للدفتر")
        
        if submitted:
            if final_customer and amount > 0:
                # تجهيز السطر الجديد
                new_row = [
                    str(uuid.uuid4()),      # id
                    final_customer,         # customer
                    amount,                 # amount
                    "debt",                 # type
                    "N/A",                  # method
                    notes if notes else "تسجيل دين", # notes
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S") # date
                ]
                # إرسال السطر مباشرة لجدول جوجل (متزامن لحظياً)
                sheet.append_row(new_row)
                st.success(f"تم تسجيل دين بقيمة {amount} د.ل على {final_customer} بنجاح!")
                st.rerun() # تحديث الشاشة
            else:
                st.error("الرجاء إدخال اسم الزبون والقيمة بشكل صحيح.")

    st.markdown("---")
    st.markdown("### آخر 5 حركات مسجلة")
    if not df.empty:
        # عرض آخر الحركات بترتيب عكسي
        recent_df = df.tail(5).iloc[::-1][["date", "customer", "amount", "type", "notes"]]
        st.dataframe(recent_df, use_container_width=True, hide_index=True)
    else:
        st.info("لا توجد حركات مسجلة بعد.")

# ----------------- التبويب الثاني -----------------
with tab2:
    st.markdown("### البحث والسداد")
    if not df.empty:
        search_query = st.selectbox("ابحث عن الزبون", options=[""] + sorted(df["customer"].unique().tolist()))
        
        if search_query:
            cust_df = df[df["customer"] == search_query]
            
            # حساب الإجمالي
            total_debt = cust_df[cust_df["type"] == "debt"]["amount"].sum()
            total_paid = cust_df[cust_df["type"] == "payment"]["amount"].sum()
            balance = total_debt - total_paid
            
            st.markdown(f"<h4 style='color: #4f46e5;'>كشف حساب: {search_query}</h4>", unsafe_allow_html=True)
            
            if balance > 0:
                st.markdown(f"<div class='metric-card danger-text'>إجمالي الدين المطلوب: {balance:.2f} د.ل</div><br>", unsafe_allow_html=True)
            elif balance < 0:
                st.markdown(f"<div class='metric-card success-text'>رصيد فائض للزبون: {abs(balance):.2f} د.ل</div><br>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='metric-card success-text'>تم السداد بالكامل (0.00 د.ل)</div><br>", unsafe_allow_html=True)
                
            with st.expander("عرض السجل التفصيلي للزبون"):
                st.dataframe(cust_df[["date", "type", "amount", "method", "notes"]], use_container_width=True, hide_index=True)
                
            st.markdown("### إجراء عملية سداد")
            with st.form("payment_form", clear_on_submit=True):
                pay_amt = st.number_input("مبلغ السداد (د.ل)", min_value=0.0, step=1.0)
                pay_method = st.radio("طريقة الدفع", ["نقداً", "موبي كاش", "مصرفي باي"], horizontal=True)
                pay_submit = st.form_submit_button("✅ تأكيد السداد")
                
                if pay_submit and pay_amt > 0:
                    new_pay = [
                        str(uuid.uuid4()),
                        search_query,
                        pay_amt,
                        "payment",
                        pay_method,
                        f"سداد عبر {pay_method}",
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    ]
                    sheet.append_row(new_pay)
                    st.success("تم تسجيل السداد بنجاح!")
                    st.rerun()
    else:
        st.info("الدفتر فارغ حالياً.")

# ----------------- التبويب الثالث -----------------
with tab3:
    st.markdown("### إحصائيات الدفتر الكلية")
    if not df.empty:
        total_all_debt = df[df["type"] == "debt"]["amount"].sum()
        total_cash = df[(df["type"] == "payment") & (df["method"] == "نقداً")]["amount"].sum()
        total_elec = df[(df["type"] == "payment") & (df["method"] != "نقداً")]["amount"].sum()
        remaining = total_all_debt - (total_cash + total_elec)
        
        c1, c2 = st.columns(2)
        c1.metric("إجمالي الديون المسجلة", f"{total_all_debt:.2f} د.ل")
        c2.metric("الديون المتبقية (قيد التحصيل)", f"{max(0, remaining):.2f} د.ل")
        
        c3, c4 = st.columns(2)
        c3.metric("إجمالي السداد (نقداً)", f"{total_cash:.2f} د.ل")
        c4.metric("إجمالي السداد (إلكتروني)", f"{total_elec:.2f} د.ل")
    else:
        st.info("لا توجد بيانات لحساب الإحصائيات.")