# -*- coding: utf-8 -*-
"""
Script to safely enhance backend/templates/admin.html with:
1. Institution validity monitoring (Day 10 alerts, expired badges, active countdowns).
2. Renewal requests management section with one-click approval & 10-day extension.
3. Quick +10 days extension button on each institution row.
4. Validity filter in the institutions search bar.
5. Host name ('اسم المنشط') and Institution column in Rooms table.
6. Search by host name in Rooms search.
7. Stat cards on Dashboard for Day 10 institutions and pending renewal requests.
"""
import sys
import re

admin_file = r'backend/templates/admin.html'

with open(admin_file, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update API_ENDPOINTS to include renewalRequests
old_api_endpoints = """        const API_ENDPOINTS = {
            institutions: '/api/admin/institutions',
            quotes: '/api/admin/quotes',"""

new_api_endpoints = """        const API_ENDPOINTS = {
            institutions: '/api/admin/institutions',
            renewalRequests: '/api/admin/renewal-requests',
            quotes: '/api/admin/quotes',"""

if old_api_endpoints in content:
    content = content.replace(old_api_endpoints, new_api_endpoints, 1)
    print("[OK] Updated API_ENDPOINTS")
else:
    print("[SKIP/WARN] API_ENDPOINTS pattern not found verbatim")

# 2. Add stat cards in Dashboard stats-grid
old_stats_grid = """                <div class="stat-card" onclick="switchTab('institutions')">
                    <i class="fas fa-university"></i>
                    <h3 id="total-institutions">0</h3>
                    <p>تسيير المؤسسات</p>
                </div>
                <div class="stat-card" onclick="switchTab('quotes')">"""

new_stats_grid = """                <div class="stat-card" onclick="switchTab('institutions')">
                    <i class="fas fa-university"></i>
                    <h3 id="total-institutions">0</h3>
                    <p>تسيير المؤسسات</p>
                </div>
                <div class="stat-card" onclick="filterByValidity('day10')" style="border-bottom: 3px solid #f59e0b; cursor: pointer;">
                    <i class="fas fa-exclamation-triangle" style="color: #f59e0b;"></i>
                    <h3 id="total-day10-inst" style="color: #b45309;">0</h3>
                    <p>مؤسسات في اليوم العاشر</p>
                </div>
                <div class="stat-card" onclick="switchTab('institutions')" style="border-bottom: 3px solid #3b82f6; cursor: pointer;">
                    <i class="fas fa-envelope-open-text" style="color: #3b82f6;"></i>
                    <h3 id="total-renewal-requests" style="color: #1d4ed8;">0</h3>
                    <p>طلبات التجديد المعلقة</p>
                </div>
                <div class="stat-card" onclick="switchTab('quotes')">"""

if old_stats_grid in content:
    content = content.replace(old_stats_grid, new_stats_grid, 1)
    print("[OK] Added dashboard validity & renewal stat cards")
else:
    print("[SKIP/WARN] Stats grid pattern not matched verbatim")

# 3. Add Renewal Requests container & Validity filter in #institutions tab
old_inst_tab_header = """            <div class="action-buttons">
                <button type="button" class="btn btn-primary" onclick="openAddInstitutionModal()">
                    <i class="fas fa-plus"></i> إضافة مؤسسة جديدة
                </button>
                <button type="button" class="btn btn-success" onclick="exportInstitutions()">
                    <i class="fas fa-download"></i> تصدير المؤسسات
                </button>
                <button type="button" class="btn btn-warning" onclick="loadInstitutions()">
                    <i class="fas fa-sync-alt"></i> تحديث
                </button>
            </div>

            <div class="table-header">
                <h3>إدارة المؤسسات المسجلة</h3>
                <div class="search-box">
                    <input type="text" id="search-institutions" placeholder="بحث باسم المؤسسة، المسؤول، البريد..." aria-label="بحث في المؤسسات">
                    <select id="filter-institutions-type">
                        <option value="">جميع أنواع المؤسسات</option>
                        <option value="educational">تربوية / تعليمية</option>
                        <option value="cultural">ثقافية / شبابية</option>
                    </select>
                    <select id="filter-institutions-role">
                        <option value="">جميع الصفات</option>
                        <option value="teacher">أستاذ / مؤطر</option>
                        <option value="host">منشط / قائد نشاط</option>
                    </select>
                    <button type="button" onclick="searchInstitutions()"><i class="fas fa-search"></i> بحث</button>"""

new_inst_tab_header = """            <div class="action-buttons">
                <button type="button" class="btn btn-primary" onclick="openAddInstitutionModal()">
                    <i class="fas fa-plus"></i> إضافة مؤسسة جديدة
                </button>
                <button type="button" class="btn btn-success" onclick="exportInstitutions()">
                    <i class="fas fa-download"></i> تصدير المؤسسات
                </button>
                <button type="button" class="btn btn-warning" onclick="loadInstitutions(); loadRenewalRequests();">
                    <i class="fas fa-sync-alt"></i> تحديث
                </button>
            </div>

            <!-- حاوية طلبات تجديد تسجيل المؤسسات المعلقة -->
            <div id="renewal-requests-wrapper" style="margin-bottom: 25px;"></div>

            <div class="table-header">
                <h3>إدارة المؤسسات ومتابعة وضعية الصلاحية</h3>
                <div class="search-box">
                    <input type="text" id="search-institutions" placeholder="بحث باسم المؤسسة، المسؤول، البريد..." aria-label="بحث في المؤسسات">
                    <select id="filter-institutions-type" onchange="searchInstitutions()">
                        <option value="">جميع أنواع المؤسسات</option>
                        <option value="educational">تربوية / تعليمية</option>
                        <option value="cultural">ثقافية / شبابية</option>
                    </select>
                    <select id="filter-institutions-role" onchange="searchInstitutions()">
                        <option value="">جميع الصفات</option>
                        <option value="teacher">أستاذ / مؤطر</option>
                        <option value="host">منشط / قائد نشاط</option>
                    </select>
                    <select id="filter-institutions-validity" onchange="searchInstitutions()">
                        <option value="">جميع وضعيات الصلاحية</option>
                        <option value="active">🟢 نشطة (ضمن المدة)</option>
                        <option value="day10">⚠️ اليوم العاشر (مطلوب التجديد)</option>
                        <option value="expired">🔴 منتهية الصلاحية</option>
                    </select>
                    <button type="button" onclick="searchInstitutions()"><i class="fas fa-search"></i> بحث</button>"""

if old_inst_tab_header in content:
    content = content.replace(old_inst_tab_header, new_inst_tab_header, 1)
    print("[OK] Added renewal requests container & validity dropdown filter in institutions tab")
else:
    print("[SKIP/WARN] inst_tab_header pattern not matched verbatim")

# 4. In institution modal form: add validity_days input
old_inst_modal_form = """                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px;">
                        <div class="form-group">
                            <label for="inst-username"><i class="fas fa-user"></i> اسم المستخدم / المسؤول *</label>
                            <input type="text" id="inst-username" required placeholder="اسم الدخول">
                        </div>
                        <div class="form-group">
                            <label for="inst-email"><i class="fas fa-envelope"></i> البريد الإلكتروني (اختياري)</label>
                            <input type="email" id="inst-email" placeholder="name@domain.com">
                        </div>
                    </div>"""

new_inst_modal_form = """                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px;">
                        <div class="form-group">
                            <label for="inst-username"><i class="fas fa-user"></i> اسم المستخدم / المسؤول *</label>
                            <input type="text" id="inst-username" required placeholder="اسم الدخول">
                        </div>
                        <div class="form-group">
                            <label for="inst-email"><i class="fas fa-envelope"></i> البريد الإلكتروني (اختياري)</label>
                            <input type="email" id="inst-email" placeholder="name@domain.com">
                        </div>
                    </div>

                    <div class="form-group">
                        <label for="inst-validity-days"><i class="fas fa-calendar-check"></i> مدة صلاحية التسجيل (بالأيام - الافتراضي 10 أيام)</label>
                        <input type="number" id="inst-validity-days" min="1" max="365" value="10" placeholder="10">
                    </div>"""

if old_inst_modal_form in content:
    content = content.replace(old_inst_modal_form, new_inst_modal_form, 1)
    print("[OK] Added inst-validity-days input in institution modal")
else:
    print("[SKIP/WARN] inst_modal_form pattern not matched verbatim")

# 5. In switchTab / loadTabData: loadRenewalRequests when switching to institutions
old_switch_inst = """                case 'institutions':
                    loadInstitutions();
                    break;"""

new_switch_inst = """                case 'institutions':
                    loadInstitutions();
                    loadRenewalRequests();
                    break;"""

if old_switch_inst in content:
    content = content.replace(old_switch_inst, new_switch_inst, 1)
    print("[OK] Updated switchTab to load renewal requests")
else:
    print("[SKIP/WARN] switch_inst pattern not matched verbatim")

# 6. In loadDashboard: update total-day10-inst and total-renewal-requests
old_load_dash_inst = """                const totalInstEl = document.getElementById('total-institutions');
                if (totalInstEl) totalInstEl.textContent = currentData.institutions.length;"""

new_load_dash_inst = """                const totalInstEl = document.getElementById('total-institutions');
                if (totalInstEl) totalInstEl.textContent = currentData.institutions.length;

                // حساب وتحديث المؤسسات في اليوم العاشر
                const day10Count = (currentData.institutions || []).filter(i => i.is_day_10).length;
                const day10El = document.getElementById('total-day10-inst');
                if (day10El) day10El.textContent = day10Count;

                // تحميل عدد طلبات التجديد المعلقة
                try {
                    const reqRes = await apiCall(API_ENDPOINTS.renewalRequests);
                    const allReqs = (reqRes && reqRes.requests) ? reqRes.requests : (Array.isArray(reqRes) ? reqRes : []);
                    const pendingReqs = allReqs.filter(r => r.status === 'pending');
                    const reqEl = document.getElementById('total-renewal-requests');
                    if (reqEl) reqEl.textContent = pendingReqs.length;
                } catch (e) {
                    console.warn('Dashboard renewal requests check:', e);
                }"""

if old_load_dash_inst in content:
    content = content.replace(old_load_dash_inst, new_load_dash_inst, 1)
    print("[OK] Updated loadDashboard for day 10 & renewal stats")
else:
    print("[SKIP/WARN] load_dash_inst pattern not matched verbatim")

# Write changes back
with open(admin_file, 'w', encoding='utf-8') as f:
    f.write(content)

print("[SUCCESS] First round of updates applied to admin.html")
