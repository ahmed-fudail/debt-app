<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>دفتر ديون الزبائن الإلكتروني</title>
  
  <script src="https://cdn.tailwindcss.com"></script>
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap" rel="stylesheet">
  
  <style>
    :root {
      --primary: #4f46e5;
      --secondary: #ec4899;
      --whatsapp: #25D366;
      --bg-gradient: linear-gradient(135deg, #f6d365 0%, #fda085 100%);
      --glass-bg: rgba(255, 255, 255, 0.85);
      --glass-border: rgba(255, 255, 255, 0.5);
    }

    * { box-sizing: border-box; font-family: 'Cairo', sans-serif; }

    body {
      background: var(--bg-gradient);
      min-height: 100vh;
      color: #333;
      margin: 0;
      padding: 0;
    }

    /* CSS Loader */
    #loader-wrapper {
      position: fixed; inset: 0; background: #333; z-index: 9999;
      display: flex; flex-direction: column; justify-content: center; align-items: center;
      transition: opacity 0.5s ease;
    }
    .spinner {
      width: 50px; height: 50px; border: 5px solid rgba(255,255,255,0.2);
      border-top-color: #fff; border-radius: 50%; animation: spin 1s linear infinite;
    }
    @keyframes spin { to { transform: rotate(360deg); } }
    @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

    /* Glass Cards */
    .glass-card {
      background: var(--glass-bg);
      backdrop-filter: blur(10px);
      border-radius: 16px;
      border: 1px solid var(--glass-border);
      box-shadow: 0 10px 25px rgba(0,0,0,0.05);
      margin-bottom: 20px;
      padding: 20px;
    }

    .section-title {
      font-weight: 800; font-size: 1.3rem; color: #1f2937;
      border-bottom: 2px solid #e5e7eb; padding-bottom: 10px; margin-bottom: 15px;
    }

    /* Inputs & Buttons */
    .input-field {
      width: 100%; border: 2px solid #d1d5db; border-radius: 10px;
      padding: 10px 14px; font-size: 15px; outline: none; transition: 0.3s;
    }
    .input-field:focus { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.2); }

    .btn {
      border: none; color: white; font-weight: 700; padding: 10px 20px;
      border-radius: 10px; cursor: pointer; transition: 0.3s; width: 100%;
      display: flex; justify-content: center; align-items: center; gap: 8px;
    }
    .btn:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(0,0,0,0.1); }
    .btn-primary { background: var(--primary); }
    .btn-success { background: #10b981; }
    .btn-danger { background: #ef4444; }
    .btn-whatsapp { background: var(--whatsapp); color: white; }

    /* Navigation */
    .nav-tab {
      flex: 1; text-align: center; padding: 10px; font-weight: 700; font-size: 14px;
      color: #4b5563; cursor: pointer; transition: 0.3s; border-radius: 12px;
      background: rgba(255,255,255,0.5); white-space: nowrap;
    }
    .nav-tab.active { background: white; color: var(--primary); box-shadow: 0 4px 10px rgba(0,0,0,0.05); }
    
    .app-view { display: none; animation: fadeIn 0.4s ease-out; }
    .app-view.active { display: block; }

    /* Autocomplete Dropdown */
    .autocomplete-wrapper { position: relative; }
    .autocomplete-list {
      position: absolute; top: 100%; left: 0; right: 0; background: white;
      border: 1px solid #d1d5db; border-radius: 8px; max-height: 150px; overflow-y: auto;
      z-index: 50; display: none; box-shadow: 0 10px 15px rgba(0,0,0,0.1);
    }
    .autocomplete-item { padding: 10px; cursor: pointer; border-bottom: 1px solid #f3f4f6; }
    .autocomplete-item:hover { background: #f3f4f6; }

    table { width: 100%; border-collapse: collapse; }
    th, td { padding: 12px; border-bottom: 1px solid #e5e7eb; text-align: right; }
    th { background: #f9fafb; color: #4b5563; font-weight: 700; }

    /* Toast Notification */
    .toast {
      position: fixed; bottom: -100px; left: 50%; transform: translateX(-50%);
      background: #10b981; color: white; padding: 12px 24px; border-radius: 8px;
      font-weight: bold; box-shadow: 0 4px 12px rgba(0,0,0,0.15);
      transition: bottom 0.4s cubic-bezier(0.68, -0.55, 0.265, 1.55); z-index: 10000;
    }
    .toast.show { bottom: 30px; }
    .toast.error { background: #ef4444; }
    .toast.info { background: #3b82f6; }

    @media (max-width: 768px) {
      .nav-tab { padding: 8px 4px; font-size: 12px; }
    }
  </style>
</head>
<body class="p-2 md:p-4">

  <div id="loader-wrapper">
    <div class="spinner"></div>
    <div class="text-white mt-4 font-bold text-xl">جاري الاتصال بالسيرفر...</div>
  </div>

  <div id="toast" class="toast"></div>

  <div class="max-w-4xl mx-auto mt-2">
    
    <div class="text-center mb-6">
      <h1 class="text-3xl font-extrabold text-gray-800 drop-shadow-md">📒 دفتر ديون الزبائن</h1>
    </div>

    <nav class="flex flex-wrap gap-2 bg-white/40 p-2 rounded-2xl mb-6 shadow-sm">
      <div class="nav-tab active" onclick="switchView('view-main')">📝 تسجيل دين</div>
      <div class="nav-tab" onclick="switchView('view-details')">💰 تفاصيل وسداد</div>
      <div class="nav-tab" onclick="switchView('view-reports')">📈 تقارير</div>
      <div class="nav-tab" onclick="switchView('view-settings')">🔄 تحديث ومزامنة</div>
    </nav>

    <div id="view-main" class="app-view active">
      <div class="glass-card">
        <div class="section-title">إضافة دين جديد</div>
        <div class="grid md:grid-cols-2 lg:grid-cols-4 gap-4 items-end">
          
          <div class="autocomplete-wrapper">
            <label class="block text-sm font-bold text-gray-700 mb-1">اسم الزبون:</label>
            <input type="text" id="add-customer-name" placeholder="ابحث أو اكتب اسماً جديداً" class="input-field" autocomplete="off" oninput="showSuggestions(this, 'add-suggestions')">
            <div id="add-suggestions" class="autocomplete-list"></div>
          </div>

          <div>
            <label class="block text-sm font-bold text-gray-700 mb-1">القيمة (د.ل):</label>
            <input type="text" id="add-amount" placeholder="مثال: 50+20" class="input-field">
          </div>

          <div>
            <label class="block text-sm font-bold text-gray-700 mb-1">البيان / ملاحظات:</label>
            <input type="text" id="add-notes" placeholder="اختياري..." class="input-field">
          </div>

          <button onclick="recordDebt()" class="btn btn-primary h-[45px]">➕ إضافة للدفتر</button>
        </div>
      </div>

      <div class="glass-card">
        <div class="section-title">آخر الحركات (ديون وسدادات)</div>
        <div class="overflow-x-auto">
          <table>
            <thead>
              <tr>
                <th>التاريخ</th>
                <th>اسم الزبون</th>
                <th>القيمة</th>
                <th>ملاحظات</th>
              </tr>
            </thead>
            <tbody id="recent-transactions-list"></tbody>
          </table>
        </div>
      </div>
    </div>

    <div id="view-details" class="app-view">
      <div class="glass-card">
        <div class="section-title">البحث عن زبون للسداد</div>
        <div class="autocomplete-wrapper mb-4">
          <input type="text" id="search-customer" placeholder="ابحث عن اسم الزبون لعرض تفاصيله..." class="input-field" autocomplete="off" oninput="showSuggestions(this, 'search-suggestions', loadCustomerDetails)">
          <div id="search-suggestions" class="autocomplete-list"></div>
        </div>
      </div>

      <div id="customer-details-area" class="hidden">
        
        <div class="glass-card bg-blue-50/50">
          <div class="flex justify-between items-center border-b border-blue-200 pb-3 mb-4">
            <h2 class="text-xl font-bold text-blue-900" id="detail-customer-name">اسم الزبون</h2>
            <div class="text-left">
              <span class="text-sm text-gray-500 block" id="detail-total-debt-label">إجمالي الدين المطلوب:</span>
              <span class="text-2xl font-black text-red-600" id="detail-total-debt" dir="ltr">0.00 د.ل</span>
            </div>
          </div>

          <div class="grid md:grid-cols-3 gap-4 items-end">
            <div>
              <label class="block text-sm font-bold text-gray-700 mb-1">قيمة السداد (د.ل):</label>
              <input type="text" id="pay-amount" placeholder="مثال: 100" class="input-field border-green-300 focus:border-green-500">
            </div>
            <div>
              <label class="block text-sm font-bold text-gray-700 mb-1">طريقة الدفع:</label>
              <select id="pay-method" class="input-field">
                <option value="نقداً">💵 نقداً</option>
                <option value="موبي كاش">📱 موبي كاش</option>
                <option value="مصرفي باي">💳 مصرفي باي</option>
              </select>
            </div>
            <button onclick="processPayment()" class="btn btn-success h-[45px]">✅ سداد القيمة</button>
          </div>
        </div>

        <div class="glass-card">
          <div class="section-title">التفاصيل</div>
          
          <div id="payment-success-msg" class="hidden text-center p-6">
            <div class="text-5xl mb-2">🎉</div>
            <h3 class="text-2xl font-bold text-green-600">تم السداد بالكامل</h3>
            <p id="overpay-msg" class="text-lg font-bold text-green-700 mt-2"></p>
          </div>

          <div id="debt-details-table-container" class="overflow-x-auto">
            <table>
              <thead>
                <tr>
                  <th>التاريخ</th>
                  <th>البيان</th>
                  <th>النوع</th>
                  <th>القيمة (د.ل)</th>
                </tr>
              </thead>
              <tbody id="debt-details-list"></tbody>
            </table>
          </div>
        </div>

      </div>
    </div>

    <div id="view-reports" class="app-view">
      <div class="glass-card">
        <div class="section-title">إحصائيات الدفتر الكلية</div>
        
        <div class="grid md:grid-cols-2 gap-4 mt-4">
          <div class="bg-white/70 p-5 rounded-xl border-r-4 border-red-500 shadow-sm">
            <p class="text-sm font-bold text-gray-600 mb-1">إجمالي الدين العام (المسجل)</p>
            <p class="text-3xl font-black text-red-600" id="stat-total-debt">0.00 د.ل</p>
          </div>
          
          <div class="bg-white/70 p-5 rounded-xl border-r-4 border-blue-500 shadow-sm">
            <p class="text-sm font-bold text-gray-600 mb-1">الديون المتبقية (قيد التحصيل)</p>
            <p class="text-3xl font-black text-blue-600" id="stat-remaining-debt">0.00 د.ل</p>
          </div>

          <div class="bg-white/70 p-5 rounded-xl border-r-4 border-green-500 shadow-sm">
            <p class="text-sm font-bold text-gray-600 mb-1">إجمالي السداد (نقداً)</p>
            <p class="text-3xl font-black text-green-600" id="stat-cash-paid">0.00 د.ل</p>
          </div>

          <div class="bg-white/70 p-5 rounded-xl border-r-4 border-purple-500 shadow-sm">
            <p class="text-sm font-bold text-gray-600 mb-1">إجمالي السداد (خدمات إلكترونية)</p>
            <p class="text-3xl font-black text-purple-600" id="stat-electronic-paid">0.00 د.ل</p>
          </div>
        </div>
      </div>
    </div>

    <div id="view-settings" class="app-view">
      <div class="glass-card border-green-200 text-center">
        <div class="section-title text-green-700">🔄 مزامنة البيانات يدوياً</div>
        <p class="text-gray-600 mb-4 text-sm font-bold">يقوم التطبيق بجلب البيانات عند الفتح، ولكن يمكنك جلب آخر التحديثات إذا أضاف بائع آخر بيانات الآن.</p>
        <button onclick="fetchDataFromServer()" class="btn btn-success" style="width: auto; margin: auto;">🔄 تحديث البيانات الآن</button>
      </div>

    </div>

  </div>

  <script>
    // --- 🚨 هام جداً: ضع الرابط الذي نسخته من Apps Script هنا ---
    const SCRIPT_URL = 'https://script.google.com/macros/s/AKfycbzq1A_24Qf9siGcQMsbha3VFhExA4sSpEJREDw206M3Y6HRTA0uwiqAGfgf4x_FoTBy/exec; 

    let db = {
      customers: [], 
      transactions: [] 
    };

    // جلب البيانات عند بدء تشغيل التطبيق
    async function init() {
      await fetchDataFromServer();
    }

    async function fetchDataFromServer() {
        document.getElementById('loader-wrapper').style.opacity = '1';
        document.getElementById('loader-wrapper').style.display = 'flex';
        
        try {
            const response = await fetch(SCRIPT_URL);
            const data = await response.json();
            
            // تحديث قاعدة البيانات المحلية
            db.transactions = data;
            
            // استخراج الزبائن الفريدين
            const uniqueCustomers = [...new Set(data.map(t => t.customer))];
            db.customers = uniqueCustomers;

            updateRecentTransactions();
            if(document.getElementById('view-details').classList.contains('active')) {
                if(currentDetailedCustomer) loadCustomerDetails(currentDetailedCustomer);
            }
            if(document.getElementById('view-reports').classList.contains('active')) renderStatistics();
            
            showToast('تم تحديث البيانات مع السيرفر', 'info');
        } catch (error) {
            console.error(error);
            showToast('حدث خطأ في الاتصال بالإنترنت', 'error');
        } finally {
            document.getElementById('loader-wrapper').style.opacity = '0';
            setTimeout(() => document.getElementById('loader-wrapper').style.display = 'none', 500);
        }
    }

    async function pushTransactionToServer(transaction) {
        // إضافة مؤقتة للشاشة لسرعة الاستجابة
        db.transactions.push(transaction);
        if (!db.customers.includes(transaction.customer)) db.customers.push(transaction.customer);
        
        updateRecentTransactions();
        showToast('جاري الحفظ في السيرفر...');

        try {
            const response = await fetch(SCRIPT_URL, {
                method: 'POST',
                // يجب استخدام text/plain مع Google Apps Script لتجنب مشاكل CORS
                headers: { 'Content-Type': 'text/plain;charset=utf-8' }, 
                body: JSON.stringify({ action: 'append', transaction: transaction })
            });
            const result = await response.json();
            if(result.status === 'success' || result.status === 'exists') {
                showToast('تم الحفظ بنجاح', 'success');
            }
        } catch (error) {
            console.error(error);
            showToast('خطأ في إرسال البيانات للجدول', 'error');
            // هنا يمكن إضافة منطق لحفظ الحركة محلياً وإعادة إرسالها لاحقاً
        }
    }

    // --- ID Generators ---
    function generateUUID() {
      if (typeof crypto !== 'undefined' && crypto.randomUUID) {
        return crypto.randomUUID();
      }
      return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
        var r = Math.random() * 16 | 0, v = c == 'x' ? r : (r & 0x3 | 0x8);
        return v.toString(16);
      });
    }

    // --- Toast Notification ---
    let toastTimeout;
    function showToast(message, type = 'success') {
      const toastEl = document.getElementById('toast');
      toastEl.textContent = message;
      
      toastEl.classList.remove('error', 'info');
      if(type === 'error') toastEl.classList.add('error');
      if(type === 'info') toastEl.classList.add('info');

      toastEl.classList.add('show');
      
      clearTimeout(toastTimeout);
      toastTimeout = setTimeout(() => {
        toastEl.classList.remove('show');
      }, 3000);
    }

    // --- Navigation ---
    function switchView(viewId) {
      document.querySelectorAll('.app-view').forEach(v => v.classList.remove('active'));
      document.getElementById(viewId).classList.add('active');
      document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
      event.currentTarget.classList.add('active');

      if(viewId === 'view-main') updateRecentTransactions();
      if(viewId === 'view-reports') renderStatistics();
    }

    // --- Autocomplete Logic ---
    function showSuggestions(inputEl, listId, onSelectCallback = null) {
      const val = inputEl.value.trim();
      const listEl = document.getElementById(listId);
      listEl.innerHTML = '';
      
      if (!val) { listEl.style.display = 'none'; return; }

      const matches = db.customers.filter(c => c.includes(val));
      
      if (matches.length > 0) {
        matches.forEach(match => {
          const div = document.createElement('div');
          div.className = 'autocomplete-item';
          div.textContent = match;
          div.onclick = () => {
            inputEl.value = match;
            listEl.style.display = 'none';
            if(onSelectCallback) onSelectCallback(match);
          };
          listEl.appendChild(div);
        });
        listEl.style.display = 'block';
      } else {
        listEl.style.display = 'none';
      }
    }

    document.addEventListener('click', function(e) {
      document.querySelectorAll('.autocomplete-list').forEach(el => el.style.display = 'none');
    });

    function evalExpression(str) {
      try {
        if (!/^[0-9+\.\s]+$/.test(str)) return null;
        const result = new Function(`return ${str}`)();
        return isNaN(result) ? null : result;
      } catch (e) { return null; }
    }

    // --- View 1: Add Debt ---
    function recordDebt() {
      const customer = document.getElementById('add-customer-name').value.trim();
      const amountStr = document.getElementById('add-amount').value;
      const notes = document.getElementById('add-notes').value.trim();

      const amount = evalExpression(amountStr);

      if (!customer) { showToast('الرجاء إدخال اسم الزبون', 'error'); return; }
      if (!amount || amount <= 0) { showToast('الرجاء إدخال قيمة صحيحة', 'error'); return; }

      const newTrans = {
        id: generateUUID(),
        customer: customer,
        type: 'debt',
        amount: amount,
        method: 'N/A',
        notes: notes || "تسجيل دين",
        date: new Date().toISOString()
      };

      document.getElementById('add-customer-name').value = '';
      document.getElementById('add-amount').value = '';
      document.getElementById('add-notes').value = '';
      
      pushTransactionToServer(newTrans);
    }

    function updateRecentTransactions() {
      const tbody = document.getElementById('recent-transactions-list');
      tbody.innerHTML = '';
      
      // الترتيب حسب التاريخ الأحدث أولاً
      const sortedTrans = [...db.transactions].sort((a,b) => new Date(a.date) - new Date(b.date));
      const recent = sortedTrans.reverse().slice(0, 5);
      
      if(recent.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="text-center text-gray-500">لا توجد حركات مسجلة بعد</td></tr>';
        return;
      }

      recent.forEach(t => {
        const isDebt = t.type === 'debt';
        const color = isDebt ? 'text-red-600' : 'text-green-600';
        const prefix = isDebt ? '+' : '-';
        const defaultNote = isDebt ? 'تسجيل دين' : `سداد (${t.method || ''})`;

        // تحويل القيمة إلى رقم (لو كانت قادمة من جوجل كسترينج)
        const amtVal = parseFloat(t.amount);

        tbody.innerHTML += `
          <tr>
            <td>${new Date(t.date).toLocaleDateString('ar-LY')}</td>
            <td class="font-bold">${t.customer}</td>
            <td class="${color} font-bold" dir="ltr">${prefix}${amtVal.toFixed(2)} د.ل</td>
            <td class="text-gray-500 text-sm">${t.notes || defaultNote}</td>
          </tr>
        `;
      });
    }

    // --- View 2: Details & Payment ---
    let currentDetailedCustomer = '';

    function loadCustomerDetails(customerName) {
      if(!customerName) customerName = document.getElementById('search-customer').value.trim();
      if(!customerName || !db.customers.includes(customerName)) return;

      currentDetailedCustomer = customerName;
      document.getElementById('customer-details-area').classList.remove('hidden');
      document.getElementById('detail-customer-name').textContent = customerName;
      
      document.getElementById('payment-success-msg').classList.add('hidden');
      document.getElementById('debt-details-table-container').classList.remove('hidden');
      document.getElementById('pay-amount').value = '';
      
      refreshCustomerLedger();
    }

    function refreshCustomerLedger() {
      const tbody = document.getElementById('debt-details-list');
      tbody.innerHTML = '';

      let totalDebt = 0;
      let totalPaid = 0;

      const customerTrans = db.transactions.filter(t => t.customer === currentDetailedCustomer);
      customerTrans.sort((a,b) => new Date(a.date) - new Date(b.date)); // ترتيب تصاعدي

      customerTrans.forEach(t => {
        const amtVal = parseFloat(t.amount);
        if(t.type === 'debt') totalDebt += amtVal;
        if(t.type === 'payment') totalPaid += amtVal;

        const isDebt = t.type === 'debt';
        const color = isDebt ? 'text-red-600' : 'text-green-600';
        const typeLabel = isDebt ? 'مشتريات/دين' : `سداد (${t.method})`;
        const amountDisplay = isDebt ? `+${amtVal.toFixed(2)}` : `-${amtVal.toFixed(2)}`;

        tbody.innerHTML += `
          <tr>
            <td>${new Date(t.date).toLocaleDateString('ar-LY')}</td>
            <td class="text-gray-600 text-sm">${t.notes || '-'}</td>
            <td class="font-bold ${color} text-sm">${typeLabel}</td>
            <td class="font-bold ${color}" dir="ltr">${amountDisplay}</td>
          </tr>
        `;
      });

      const balance = totalDebt - totalPaid;
      const balanceEl = document.getElementById('detail-total-debt');
      const balanceLabelEl = document.getElementById('detail-total-debt-label');

      if (balance < 0) {
        balanceLabelEl.textContent = "رصيد فائض للزبون:";
        balanceEl.textContent = `${Math.abs(balance).toFixed(2)} د.ل`;
        balanceEl.className = "text-2xl font-black text-green-600";

        document.getElementById('debt-details-table-container').classList.add('hidden');
        document.getElementById('payment-success-msg').classList.remove('hidden');
        document.getElementById('overpay-msg').textContent = `تم تسجيل رصيد إضافي للزبون بالحساب.`;

      } else if (balance === 0) {
        balanceLabelEl.textContent = "إجمالي الدين المطلوب:";
        balanceEl.textContent = "0.00 د.ل";
        balanceEl.className = "text-2xl font-black text-green-600";

        document.getElementById('debt-details-table-container').classList.add('hidden');
        document.getElementById('payment-success-msg').classList.remove('hidden');
        document.getElementById('overpay-msg').textContent = "";

      } else {
        balanceLabelEl.textContent = "إجمالي الدين المطلوب:";
        balanceEl.textContent = `${balance.toFixed(2)} د.ل`;
        balanceEl.className = "text-2xl font-black text-red-600";

        document.getElementById('debt-details-table-container').classList.remove('hidden');
        document.getElementById('payment-success-msg').classList.add('hidden');
      }

      if (customerTrans.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="text-center text-gray-500">لا توجد حركات لهذا الزبون</td></tr>';
      }
    }

    function processPayment() {
      const amountStr = document.getElementById('pay-amount').value;
      const method = document.getElementById('pay-method').value;
      const amount = evalExpression(amountStr);

      if(!currentDetailedCustomer) return;
      if(!amount || amount <= 0) { showToast('الرجاء إدخال قيمة صحيحة للسداد', 'error'); return; }

      const newPay = {
        id: generateUUID(),
        customer: currentDetailedCustomer,
        type: 'payment',
        amount: amount,
        method: method,
        notes: `سداد ${method}`,
        date: new Date().toISOString()
      };

      document.getElementById('pay-amount').value = '';
      pushTransactionToServer(newPay);
      
      // التحديث يدوياً لتظهر فوراً بالشاشة
      setTimeout(() => { refreshCustomerLedger(); }, 500);
    }

    // --- View 3: Reports & Statistics ---
    function renderStatistics() {
      let totalDebtIssued = 0;
      let totalCashPaid = 0;
      let totalElectronicPaid = 0;

      db.transactions.forEach(t => {
        const amtVal = parseFloat(t.amount);
        if (t.type === 'debt') {
          totalDebtIssued += amtVal;
        } else if (t.type === 'payment') {
          if (t.method === 'نقداً') {
            totalCashPaid += amtVal;
          } else {
            totalElectronicPaid += amtVal;
          }
        }
      });

      const totalPaidOverall = totalCashPaid + totalElectronicPaid;
      const remainingDebt = totalDebtIssued - totalPaidOverall;

      document.getElementById('stat-total-debt').textContent = `${totalDebtIssued.toFixed(2)} د.ل`;
      document.getElementById('stat-cash-paid').textContent = `${totalCashPaid.toFixed(2)} د.ل`;
      document.getElementById('stat-electronic-paid').textContent = `${totalElectronicPaid.toFixed(2)} د.ل`;
      document.getElementById('stat-remaining-debt').textContent = `${Math.max(0, remainingDebt).toFixed(2)} د.ل`;
    }

    window.onload = init;
  </script>
</body>
</html>
