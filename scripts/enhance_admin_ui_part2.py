# -*- coding: utf-8 -*-
"""
Part 2: Enhance admin.html with:
1. Validity status display in displayInstitutions (Day 10 alert, expired badge, active badge).
2. Quick extend validity button in institutions actions.
3. Renewal requests display and approval functions.
4. Validity filter logic in searchInstitutions & clearFilters.
5. filterByValidity helper function.
6. validity_days handling in openAddInstitutionModal, editInstitution, saveInstitution.
7. Complete validity info in viewInstitution.
8. Host name and institution columns in displayRooms.
9. Host name and institution in searchRooms and viewRoom.
"""
import sys

admin_file = r'backend/templates/admin.html'

with open(admin_file, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update displayInstitutions
old_display_inst = """        function displayInstitutions(institutions) {
            const container = document.getElementById('institutions-table-container');
            if (!container) return;

            if (!institutions || institutions.length === 0) {
                container.innerHTML =
                    '<div class="empty-state"><i class="fas fa-school"></i><p>لا توجد مؤسسات مسجلة حتى الآن</p></div>';
                return;
            }

            const html = `
                <div class="table-responsive">
                    <table>
                        <thead>
                            <tr>
                                <th>#</th>
                                <th>اسم المؤسسة</th>
                                <th>نوع المؤسسة</th>
                                <th>المسؤول</th>
                                <th>الصفة</th>
                                <th>البريد الإلكتروني</th>
                                <th>الغرف المنشأة</th>
                                <th>تاريخ التسجيل</th>
                                <th>الإجراءات</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${institutions.map(inst => {
                                const typeBadgeClass = inst.type === 'cultural' ? 'status-pending' : 'status-active';
                                const roleBadgeClass = inst.role === 'host' ? 'status-completed' : 'status-active';
                                const roomsCount = inst.rooms_count !== undefined ? inst.rooms_count : 0;
                                return `
                                <tr>
                                    <td><strong>#${inst.id}</strong></td>
                                    <td>
                                        <div style="font-weight: 700; color: #2c3e50;">
                                            <i class="fas ${inst.type === 'cultural' ? 'fa-theater-masks' : 'fa-graduation-cap'}" style="margin-left: 6px; color: #3b82f6;"></i>
                                            ${inst.name}
                                        </div>
                                    </td>
                                    <td>
                                        <span class="status-badge ${typeBadgeClass}">
                                            ${getInstitutionTypeName(inst.type)}
                                        </span>
                                    </td>
                                    <td>${inst.username}</td>
                                    <td>
                                        <span class="status-badge ${roleBadgeClass}">
                                            ${getInstitutionRoleName(inst.role)}
                                        </span>
                                    </td>
                                    <td style="direction: ltr; text-align: right;">${inst.email || '—'}</td>
                                    <td>
                                        <span style="font-weight: bold; background: #e2e8f0; padding: 3px 8px; border-radius: 6px;">
                                            ${roomsCount}
                                        </span>
                                    </td>
                                    <td>${formatArabicDate(inst.created_at)}</td>
                                    <td>
                                        <div class="table-actions">
                                            <button class="btn btn-primary btn-sm" onclick="viewInstitution(${inst.id})" title="عرض التفاصيل">
                                                <i class="fas fa-eye"></i> عرض
                                            </button>
                                            <button class="btn btn-warning btn-sm" onclick="editInstitution(${inst.id})" title="تعديل">
                                                <i class="fas fa-edit"></i> تعديل
                                            </button>
                                            <button class="btn btn-danger btn-sm" onclick="deleteInstitution(${inst.id}, '${(inst.name || '').replace(/'/g, "\\\\'")}')" title="حذف">
                                                <i class="fas fa-trash"></i> حذف
                                            </button>
                                        </div>
                                    </td>
                                </tr>
                                `;
                            }).join('')}
                        </tbody>
                    </table>
                </div>
            `;
            container.innerHTML = html;
        }"""

new_display_inst = """        function displayInstitutions(institutions) {
            const container = document.getElementById('institutions-table-container');
            if (!container) return;

            if (!institutions || institutions.length === 0) {
                container.innerHTML =
                    '<div class="empty-state"><i class="fas fa-school"></i><p>لا توجد مؤسسات مسجلة حتى الآن</p></div>';
                return;
            }

            const html = `
                <div class="table-responsive">
                    <table>
                        <thead>
                            <tr>
                                <th>#</th>
                                <th>اسم المؤسسة</th>
                                <th>نوع المؤسسة</th>
                                <th>المسؤول</th>
                                <th>الصفة</th>
                                <th>وضعية الصلاحية (10 أيام)</th>
                                <th>الغرف</th>
                                <th>البريد الإلكتروني</th>
                                <th>تاريخ التسجيل</th>
                                <th>الإجراءات</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${institutions.map(inst => {
                                const typeBadgeClass = inst.type === 'cultural' ? 'status-pending' : 'status-active';
                                const roleBadgeClass = inst.role === 'host' ? 'status-completed' : 'status-active';
                                const roomsCount = inst.rooms_count !== undefined ? inst.rooms_count : 0;
                                const totalDays = inst.validity_days || 10;
                                const curDay = inst.current_day || 1;
                                const remaining = inst.days_remaining !== undefined ? inst.days_remaining : (totalDays - curDay + 1);

                                let validityBadge = '';
                                if (inst.is_day_10) {
                                    validityBadge = `<span class="status-badge" style="background:#fef3c7; color:#b45309; border:1px solid #f59e0b; font-weight:700;"><i class="fas fa-exclamation-triangle"></i> اليوم العاشر (مطلوب التجديد)</span>`;
                                } else if (inst.is_expired) {
                                    validityBadge = `<span class="status-badge" style="background:#fee2e2; color:#b91c1c; border:1px solid #ef4444; font-weight:700;"><i class="fas fa-times-circle"></i> منتهية (${totalDays} يوماً)</span>`;
                                } else {
                                    validityBadge = `<span class="status-badge" style="background:#dcfce7; color:#15803d; border:1px solid #22c55e; font-weight:600;"><i class="fas fa-check-circle"></i> نشطة (متبقي ${remaining} يوم)</span>`;
                                }

                                return `
                                <tr>
                                    <td><strong>#${inst.id}</strong></td>
                                    <td>
                                        <div style="font-weight: 700; color: #2c3e50;">
                                            <i class="fas ${inst.type === 'cultural' ? 'fa-theater-masks' : 'fa-graduation-cap'}" style="margin-left: 6px; color: #3b82f6;"></i>
                                            ${inst.name}
                                        </div>
                                    </td>
                                    <td>
                                        <span class="status-badge ${typeBadgeClass}">
                                            ${getInstitutionTypeName(inst.type)}
                                        </span>
                                    </td>
                                    <td>${inst.username}</td>
                                    <td>
                                        <span class="status-badge ${roleBadgeClass}">
                                            ${getInstitutionRoleName(inst.role)}
                                        </span>
                                    </td>
                                    <td>${validityBadge}</td>
                                    <td>
                                        <span style="font-weight: bold; background: #e2e8f0; padding: 3px 8px; border-radius: 6px;">
                                            ${roomsCount}
                                        </span>
                                    </td>
                                    <td style="direction: ltr; text-align: right; font-size: 0.88rem;">${inst.email || '—'}</td>
                                    <td style="font-size: 0.88rem;">${formatArabicDate(inst.created_at)}</td>
                                    <td>
                                        <div class="table-actions" style="display: flex; gap: 5px; flex-wrap: wrap;">
                                            <button class="btn btn-success btn-sm" onclick="quickExtendInstitution(${inst.id}, '${(inst.name || '').replace(/'/g, "\\\\'")}')" title="تمديد الصلاحية 10 أيام إضافية">
                                                <i class="fas fa-calendar-plus"></i> تمديد 10 أيام
                                            </button>
                                            <button class="btn btn-primary btn-sm" onclick="viewInstitution(${inst.id})" title="عرض التفاصيل">
                                                <i class="fas fa-eye"></i>
                                            </button>
                                            <button class="btn btn-warning btn-sm" onclick="editInstitution(${inst.id})" title="تعديل">
                                                <i class="fas fa-edit"></i>
                                            </button>
                                            <button class="btn btn-danger btn-sm" onclick="deleteInstitution(${inst.id}, '${(inst.name || '').replace(/'/g, "\\\\'")}')" title="حذف">
                                                <i class="fas fa-trash"></i>
                                            </button>
                                        </div>
                                    </td>
                                </tr>
                                `;
                            }).join('')}
                        </tbody>
                    </table>
                </div>
            `;
            container.innerHTML = html;
        }"""

if old_display_inst in content:
    content = content.replace(old_display_inst, new_display_inst, 1)
    print("[OK] Replaced displayInstitutions with validity & quick extend button")
else:
    print("[SKIP/WARN] displayInstitutions not matched verbatim")

# 2. Update searchInstitutions
old_search_inst = """        function searchInstitutions() {
            const query = (document.getElementById('search-institutions').value || '').trim().toLowerCase();
            const typeFilter = document.getElementById('filter-institutions-type').value;
            const roleFilter = document.getElementById('filter-institutions-role').value;

            const filtered = (currentData.institutions || []).filter(inst => {
                const matchQuery = !query ||
                    (inst.name && inst.name.toLowerCase().includes(query)) ||
                    (inst.username && inst.username.toLowerCase().includes(query)) ||
                    (inst.email && inst.email.toLowerCase().includes(query));

                const matchType = !typeFilter || inst.type === typeFilter;
                const matchRole = !roleFilter || inst.role === roleFilter;

                return matchQuery && matchType && matchRole;
            });

            displayInstitutions(filtered);
        }"""

new_search_inst = """        function searchInstitutions() {
            const query = (document.getElementById('search-institutions').value || '').trim().toLowerCase();
            const typeFilter = document.getElementById('filter-institutions-type') ? document.getElementById('filter-institutions-type').value : '';
            const roleFilter = document.getElementById('filter-institutions-role') ? document.getElementById('filter-institutions-role').value : '';
            const validityFilter = document.getElementById('filter-institutions-validity') ? document.getElementById('filter-institutions-validity').value : '';

            const filtered = (currentData.institutions || []).filter(inst => {
                const matchQuery = !query ||
                    (inst.name && inst.name.toLowerCase().includes(query)) ||
                    (inst.username && inst.username.toLowerCase().includes(query)) ||
                    (inst.email && inst.email.toLowerCase().includes(query));

                const matchType = !typeFilter || inst.type === typeFilter;
                const matchRole = !roleFilter || inst.role === roleFilter;

                let matchValidity = true;
                if (validityFilter === 'day10') {
                    matchValidity = !!inst.is_day_10;
                } else if (validityFilter === 'expired') {
                    matchValidity = !!inst.is_expired;
                } else if (validityFilter === 'active') {
                    matchValidity = !inst.is_expired && !inst.is_day_10;
                }

                return matchQuery && matchType && matchRole && matchValidity;
            });

            displayInstitutions(filtered);
        }

        function filterByValidity(status) {
            switchTab('institutions');
            const selectEl = document.getElementById('filter-institutions-validity');
            if (selectEl) {
                selectEl.value = status;
                searchInstitutions();
            }
        }"""

if old_search_inst in content:
    content = content.replace(old_search_inst, new_search_inst, 1)
    print("[OK] Updated searchInstitutions & added filterByValidity")
else:
    print("[SKIP/WARN] searchInstitutions not matched verbatim")

# 3. Update modal functions: openAddInstitutionModal, editInstitution, saveInstitution
old_modal_funcs = """        function openAddInstitutionModal() {
            document.getElementById('institutionForm').reset();
            document.getElementById('inst-id').value = '';
            document.getElementById('institutionModalTitle').innerHTML = '<i class="fas fa-school"></i> إضافة مؤسسة جديدة';
            document.getElementById('inst-password').required = true;
            document.getElementById('inst-password-hint').textContent = '(مطلوبة)';
            document.getElementById('institutionModal').style.display = 'block';
        }

        function closeInstitutionModal() {
            document.getElementById('institutionModal').style.display = 'none';
            document.getElementById('institutionForm').reset();
        }

        async function editInstitution(id) {
            try {
                const inst = (currentData.institutions || []).find(i => i.id === id);
                if (!inst) {
                    showAlert('لم يتم العثور على المؤسسة', 'error');
                    return;
                }

                document.getElementById('inst-id').value = inst.id;
                document.getElementById('inst-name').value = inst.name || '';
                document.getElementById('inst-type').value = inst.type || 'educational';
                document.getElementById('inst-role').value = inst.role || 'teacher';
                document.getElementById('inst-username').value = inst.username || '';
                document.getElementById('inst-email').value = inst.email || '';
                document.getElementById('inst-password').value = '';
                document.getElementById('inst-password').required = false;
                document.getElementById('inst-password-hint').textContent = '(اتركها فارغة للإبقاء على الحالية)';
                document.getElementById('institutionModalTitle').innerHTML = '<i class="fas fa-edit"></i> تعديل بيانات المؤسسة: ' + inst.name;
                document.getElementById('institutionModal').style.display = 'block';
            } catch (error) {
                console.error('Error opening edit institution modal:', error);
                showAlert('خطأ أثناء تجهيز تعديل المؤسسة', 'error');
            }
        }

        async function saveInstitution(event) {
            event.preventDefault();
            const id = document.getElementById('inst-id').value;
            const isEdit = !!id;

            const name = document.getElementById('inst-name').value.trim();
            const type = document.getElementById('inst-type').value;
            const role = document.getElementById('inst-role').value;
            const username = document.getElementById('inst-username').value.trim();
            const email = document.getElementById('inst-email').value.trim();
            const password = document.getElementById('inst-password').value;

            if (!name || !username) {
                showAlert('يرجى ملء اسم المؤسسة واسم المستخدم', 'warning');
                return;
            }

            if (!isEdit && !password) {
                showAlert('يرجى إدخال كلمة المرور للمؤسسة الجديدة', 'warning');
                return;
            }

            const payload = {
                name: name,
                type: type,
                role: role,
                username: username,
                email: email
            };
            if (password) {
                payload.password = password;
            }"""

new_modal_funcs = """        function openAddInstitutionModal() {
            document.getElementById('institutionForm').reset();
            document.getElementById('inst-id').value = '';
            const validityInput = document.getElementById('inst-validity-days');
            if (validityInput) validityInput.value = '10';
            document.getElementById('institutionModalTitle').innerHTML = '<i class="fas fa-school"></i> إضافة مؤسسة جديدة';
            document.getElementById('inst-password').required = true;
            document.getElementById('inst-password-hint').textContent = '(مطلوبة)';
            document.getElementById('institutionModal').style.display = 'block';
        }

        function closeInstitutionModal() {
            document.getElementById('institutionModal').style.display = 'none';
            document.getElementById('institutionForm').reset();
        }

        async function editInstitution(id) {
            try {
                const inst = (currentData.institutions || []).find(i => i.id === id);
                if (!inst) {
                    showAlert('لم يتم العثور على المؤسسة', 'error');
                    return;
                }

                document.getElementById('inst-id').value = inst.id;
                document.getElementById('inst-name').value = inst.name || '';
                document.getElementById('inst-type').value = inst.type || 'educational';
                document.getElementById('inst-role').value = inst.role || 'teacher';
                document.getElementById('inst-username').value = inst.username || '';
                document.getElementById('inst-email').value = inst.email || '';
                const validityInput = document.getElementById('inst-validity-days');
                if (validityInput) validityInput.value = inst.validity_days || 10;
                document.getElementById('inst-password').value = '';
                document.getElementById('inst-password').required = false;
                document.getElementById('inst-password-hint').textContent = '(اتركها فارغة للإبقاء على الحالية)';
                document.getElementById('institutionModalTitle').innerHTML = '<i class="fas fa-edit"></i> تعديل بيانات المؤسسة: ' + inst.name;
                document.getElementById('institutionModal').style.display = 'block';
            } catch (error) {
                console.error('Error opening edit institution modal:', error);
                showAlert('خطأ أثناء تجهيز تعديل المؤسسة', 'error');
            }
        }

        async function saveInstitution(event) {
            event.preventDefault();
            const id = document.getElementById('inst-id').value;
            const isEdit = !!id;

            const name = document.getElementById('inst-name').value.trim();
            const type = document.getElementById('inst-type').value;
            const role = document.getElementById('inst-role').value;
            const username = document.getElementById('inst-username').value.trim();
            const email = document.getElementById('inst-email').value.trim();
            const password = document.getElementById('inst-password').value;
            const validityInput = document.getElementById('inst-validity-days');
            const validityDays = validityInput ? parseInt(validityInput.value) || 10 : 10;

            if (!name || !username) {
                showAlert('يرجى ملء اسم المؤسسة واسم المستخدم', 'warning');
                return;
            }

            if (!isEdit && !password) {
                showAlert('يرجى إدخال كلمة المرور للمؤسسة الجديدة', 'warning');
                return;
            }

            const payload = {
                name: name,
                type: type,
                role: role,
                username: username,
                email: email,
                validity_days: validityDays
            };
            if (password) {
                payload.password = password;
            }"""

if old_modal_funcs in content:
    content = content.replace(old_modal_funcs, new_modal_funcs, 1)
    print("[OK] Updated institution modal handlers to support validity_days")
else:
    print("[SKIP/WARN] modal_funcs not matched verbatim")

# 4. Update viewInstitution to show validity info
old_view_inst = """        function viewInstitution(id) {
            const inst = (currentData.institutions || []).find(i => i.id === id);
            if (!inst) {
                showAlert('لم يتم العثور على المؤسسة', 'error');
                return;
            }

            const content = `
                <div class="quote-details" style="display: flex; flex-direction: column; gap: 12px; font-size: 1.05rem;">
                    <p><strong><i class="fas fa-hashtag"></i> المعرف:</strong> #${inst.id}</p>
                    <p><strong><i class="fas fa-university"></i> اسم المؤسسة:</strong> ${inst.name}</p>
                    <p><strong><i class="fas fa-tag"></i> نوع المؤسسة:</strong> ${getInstitutionTypeName(inst.type)}</p>
                    <p><strong><i class="fas fa-user"></i> اسم المستخدم / المشرف:</strong> ${inst.username}</p>
                    <p><strong><i class="fas fa-id-badge"></i> الصفة المسجلة:</strong> ${getInstitutionRoleName(inst.role)}</p>
                    <p><strong><i class="fas fa-envelope"></i> البريد الإلكتروني:</strong> <span style="direction: ltr; display: inline-block;">${inst.email || '—'}</span></p>
                    <p><strong><i class="fas fa-door-open"></i> عدد الغرف المرتبطة:</strong> ${inst.rooms_count !== undefined ? inst.rooms_count : 0}</p>
                    <p><strong><i class="fas fa-calendar-alt"></i> تاريخ التسجيل:</strong> ${formatArabicDate(inst.created_at)}</p>
                </div>
            `;"""

new_view_inst = """        function viewInstitution(id) {
            const inst = (currentData.institutions || []).find(i => i.id === id);
            if (!inst) {
                showAlert('لم يتم العثور على المؤسسة', 'error');
                return;
            }

            const totalDays = inst.validity_days || 10;
            const curDay = inst.current_day || 1;
            const remaining = inst.days_remaining !== undefined ? inst.days_remaining : (totalDays - curDay + 1);
            let validityText = '🟢 نشطة وصالحة';
            if (inst.is_day_10) validityText = '⚠️ اليوم العاشر (مطلوب التجديد)';
            else if (inst.is_expired) validityText = '🔴 منتهية الصلاحية';

            const content = `
                <div class="quote-details" style="display: flex; flex-direction: column; gap: 12px; font-size: 1.05rem;">
                    <p><strong><i class="fas fa-hashtag"></i> المعرف:</strong> #${inst.id}</p>
                    <p><strong><i class="fas fa-university"></i> اسم المؤسسة:</strong> ${inst.name}</p>
                    <p><strong><i class="fas fa-tag"></i> نوع المؤسسة:</strong> ${getInstitutionTypeName(inst.type)}</p>
                    <p><strong><i class="fas fa-user"></i> اسم المستخدم / المشرف:</strong> ${inst.username}</p>
                    <p><strong><i class="fas fa-id-badge"></i> الصفة المسجلة:</strong> ${getInstitutionRoleName(inst.role)}</p>
                    <p><strong><i class="fas fa-calendar-check"></i> مدة الصلاحية:</strong> ${totalDays} يوماً (اليوم ${curDay} من ${totalDays})</p>
                    <p><strong><i class="fas fa-hourglass-half"></i> الأيام المتبقية:</strong> ${remaining} يوم</p>
                    <p><strong><i class="fas fa-shield-alt"></i> حالة الصلاحية:</strong> <strong>${validityText}</strong></p>
                    <p><strong><i class="fas fa-envelope"></i> البريد الإلكتروني:</strong> <span style="direction: ltr; display: inline-block;">${inst.email || '—'}</span></p>
                    <p><strong><i class="fas fa-door-open"></i> عدد الغرف المرتبطة:</strong> ${inst.rooms_count !== undefined ? inst.rooms_count : 0}</p>
                    <p><strong><i class="fas fa-calendar-alt"></i> تاريخ التسجيل:</strong> ${formatArabicDate(inst.created_at)}</p>
                </div>
            `;"""

if old_view_inst in content:
    content = content.replace(old_view_inst, new_view_inst, 1)
    print("[OK] Updated viewInstitution with detailed validity information")
else:
    print("[SKIP/WARN] viewInstitution not matched verbatim")

# 5. Add Renewal Requests management functions & quickExtendInstitution
renewal_funcs = """
        // ========== إدارة طلبات تجديد المؤسسات وصلاحيتها ==========
        async function loadRenewalRequests() {
            try {
                const res = await apiCall(API_ENDPOINTS.renewalRequests);
                const reqs = (res && res.requests) ? res.requests : (Array.isArray(res) ? res : []);
                currentData.renewalRequests = reqs;
                displayRenewalRequests(reqs);

                const pendingCount = reqs.filter(r => r.status === 'pending').length;
                const badgeEl = document.getElementById('total-renewal-requests');
                if (badgeEl) badgeEl.textContent = pendingCount;
            } catch (err) {
                console.warn('Could not load renewal requests:', err);
                const wrapper = document.getElementById('renewal-requests-wrapper');
                if (wrapper) wrapper.innerHTML = '';
            }
        }

        function displayRenewalRequests(requests) {
            const wrapper = document.getElementById('renewal-requests-wrapper');
            if (!wrapper) return;
            const pending = (requests || []).filter(r => r.status === 'pending');
            if (pending.length === 0) {
                wrapper.innerHTML = `
                    <div style="background: #f8fafc; border: 1px dashed #cbd5e1; border-radius: 12px; padding: 12px 18px; display: flex; align-items: center; justify-content: space-between;">
                        <span style="color: #64748b; font-size: 0.95rem;">
                            <i class="fas fa-check-circle" style="color: #10b981; margin-left: 6px;"></i> لا توجد طلبات تجديد معلقة حالياً
                        </span>
                        <button type="button" class="btn btn-secondary btn-sm" onclick="loadRenewalRequests()">
                            <i class="fas fa-sync-alt"></i> تحديث الطلبات
                        </button>
                    </div>
                `;
                return;
            }

            const cards = pending.map(req => `
                <div style="background: #fff; border: 2px solid #f59e0b; border-radius: 12px; padding: 14px 18px; margin-bottom: 10px; box-shadow: 0 4px 6px -1px rgba(245, 158, 11, 0.1);">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 10px;">
                        <div>
                            <div style="font-weight: 800; font-size: 1.1rem; color: #1e293b; display: flex; align-items: center; gap: 8px;">
                                <i class="fas fa-bell" style="color: #f59e0b;"></i>
                                <span>طلب تجديد: ${req.institution_name}</span>
                                <span class="status-badge" style="background: #fef3c7; color: #b45309; border: 1px solid #f59e0b; font-size: 0.8rem;">معلق</span>
                            </div>
                            <div style="margin-top: 6px; font-size: 0.9rem; color: #475569; display: flex; gap: 18px; flex-wrap: wrap;">
                                <span><i class="fas fa-microphone-alt" style="color: #3b82f6;"></i> اسم المنشط: <strong>${req.host_name || 'غير محدد'}</strong></span>
                                <span><i class="fas fa-envelope" style="color: #8b5cf6;"></i> ${req.email || '—'}</span>
                                <span><i class="fas fa-calendar-plus" style="color: #10b981;"></i> الأيام المطلوبة: <strong>${req.requested_days || 10} أيام</strong></span>
                                <span><i class="fas fa-clock" style="color: #64748b;"></i> تاريخ التقديم: ${formatArabicDate(req.created_at)}</span>
                            </div>
                            ${req.message ? `<div style="margin-top: 8px; font-size: 0.92rem; background: #fffbeb; padding: 6px 12px; border-radius: 6px; border-right: 3px solid #f59e0b; color: #78350f;"><strong>رسالة المؤسسة:</strong> ${req.message}</div>` : ''}
                        </div>
                        <div style="display: flex; gap: 8px; align-items: center;">
                            <button class="btn btn-success btn-sm" onclick="approveRenewalRequest(${req.id}, '${(req.institution_name || '').replace(/'/g, "\\\\'")}')">
                                <i class="fas fa-check-double"></i> موافقة وتمديد (${req.requested_days || 10} أيام)
                            </button>
                        </div>
                    </div>
                </div>
            `).join('');

            wrapper.innerHTML = `
                <div style="background: #fefce8; border: 1px solid #fde047; border-radius: 14px; padding: 15px 18px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                        <h4 style="margin: 0; color: #854d0e; font-size: 1.1rem; display: flex; align-items: center; gap: 8px;">
                            <i class="fas fa-inbox"></i> طلبات تجديد تسجيل المؤسسات الواردة (${pending.length})
                        </h4>
                        <button type="button" class="btn btn-secondary btn-sm" onclick="loadRenewalRequests()">
                            <i class="fas fa-sync-alt"></i> تحديث
                        </button>
                    </div>
                    ${cards}
                </div>
            `;
        }

        async function approveRenewalRequest(reqId, instName) {
            if (!confirm(`هل توافق على تجديد تسجيل مؤسسة "${instName}" وتمديد صلاحيتها لـ 10 أيام إضافية؟`)) return;
            try {
                const res = await apiCall(`${API_ENDPOINTS.renewalRequests}/${reqId}/approve`, {
                    method: 'POST'
                });
                showAlert(res.message || 'تمت الموافقة وتمديد الصلاحية بنجاح', 'success');
                await loadRenewalRequests();
                await loadInstitutions();
            } catch (err) {
                console.error('Error approving renewal request:', err);
                showAlert('خطأ أثناء الموافقة: ' + err.message, 'error');
            }
        }

        async function quickExtendInstitution(instId, instName) {
            if (!confirm(`تمديد صلاحية مؤسسة "${instName}" لمدة 10 أيام إضافية؟`)) return;
            try {
                const res = await apiCall(`${API_ENDPOINTS.institutions}/${instId}/extend`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ days: 10 })
                });
                showAlert(res.message || 'تم تمديد الصلاحية بنجاح لمدة 10 أيام إضافية', 'success');
                await loadInstitutions();
            } catch (err) {
                console.error('Error extending institution:', err);
                showAlert('خطأ أثناء تمديد الصلاحية: ' + err.message, 'error');
            }
        }
"""

target_before_quotes = "        // ========== إدارة الجمل =========="
if target_before_quotes in content and "async function loadRenewalRequests()" not in content:
    content = content.replace(target_before_quotes, renewal_funcs + "\n" + target_before_quotes, 1)
    print("[OK] Injected renewal requests & quick extension functions")
else:
    print("[SKIP/WARN] target_before_quotes not matched or already injected")

# 6. Update displayRooms to include host_name and institution
old_display_rooms = """        function displayRooms(rooms) {
            if (!rooms || rooms.length === 0) {
                document.getElementById('rooms-table-container').innerHTML =
                    '<div class="empty-state"><i class="fas fa-door-open"></i><p>لا توجد غرف</p></div>';
                return;
            }

            const html = `
                <div class="table-responsive">
                    <table>
                        <thead>
                            <tr>
                                <th>كود الغرفة</th>
                                <th>اسم الغرفة</th>
                                <th>اللغة</th>
                                <th>عدد اللاعبين</th>
                                <th>الحد الأقصى</th>
                                <th>نوع الغرفة</th>
                                <th>الحالة</th>
                                <th>الإجراءات</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${rooms.map(room => {
                                const playerCount = room.player_count !== undefined && room.player_count !== null
                                    ? room.player_count
                                    : 0;
                                const maxPlayers = room.max_players || 'غير محدد';
                                const isLocal = room.is_local ? ' <span class="status-badge status-pending">محلي</span>' : '';
                                return `
                                <tr>
                                    <td>${room.room_code}${isLocal}</td>
                                    <td>${room.room_name || 'غير محدد'}</td>
                                    <td>${getLanguageName(room.language)}</td>
                                    <td>${playerCount}</td>
                                    <td>${maxPlayers}</td>
                                    <td>
                                        <span class="status-badge ${room.is_private ? 'status-active' : 'status-inactive'}">
                                            ${room.is_private ? 'خاصة' : 'عامة'}
                                        </span>
                                    </td>
                                    <td>
                                        <span class="status-badge ${room.is_active ? 'status-active' : 'status-inactive'}">
                                            ${room.is_active ? 'نشط' : 'غير نشط'}
                                        </span>
                                    </td>
                                    <td>
                                        <div class="table-actions">
                                            <button class="btn btn-primary" onclick="viewRoom('${room.room_code}')">
                                                <i class="fas fa-eye"></i> عرض
                                            </button>
                                            <button class="btn btn-info btn-sm" onclick="showRoomAnswers('${room.room_code}')">
                                                <i class="fas fa-list"></i> إجابات
                                            </button>
                                            <button class="btn btn-danger" onclick="deleteRoom('${room.room_code}')">
                                                <i class="fas fa-trash"></i> حذف
                                            </button>
                                        </div>
                                    </td>
                                </tr>
                            `}).join('')}
                        </tbody>
                    </table>
                </div>
            `;
            document.getElementById('rooms-table-container').innerHTML = html;
        }"""

new_display_rooms = """        function displayRooms(rooms) {
            if (!rooms || rooms.length === 0) {
                document.getElementById('rooms-table-container').innerHTML =
                    '<div class="empty-state"><i class="fas fa-door-open"></i><p>لا توجد غرف</p></div>';
                return;
            }

            const html = `
                <div class="table-responsive">
                    <table>
                        <thead>
                            <tr>
                                <th>كود الغرفة</th>
                                <th>اسم الغرفة / النشاط</th>
                                <th>المؤسسة</th>
                                <th>اسم المنشط</th>
                                <th>اللغة</th>
                                <th>عدد اللاعبين</th>
                                <th>الحد الأقصى</th>
                                <th>نوع الغرفة</th>
                                <th>الحالة</th>
                                <th>الإجراءات</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${rooms.map(room => {
                                const playerCount = room.player_count !== undefined && room.player_count !== null
                                    ? room.player_count
                                    : 0;
                                const maxPlayers = room.max_players || 'غير محدد';
                                const isLocal = room.is_local ? ' <span class="status-badge status-pending">محلي</span>' : '';
                                const instName = room.institution ? `<span style="font-weight:600; color:#0f766e;"><i class="fas fa-school" style="margin-left:4px; color:#14b8a6;"></i>${room.institution}</span>` : '<span style="color:#94a3b8;">عام</span>';
                                const hostBadge = room.host_name ? `<span style="font-weight:700; color:#4338ca; background:#e0e7ff; padding:2px 8px; border-radius:6px; font-size:0.85rem;"><i class="fas fa-microphone-alt"></i> ${room.host_name}</span>` : '<span style="color:#94a3b8;">—</span>';
                                return `
                                <tr>
                                    <td><strong>${room.room_code}</strong>${isLocal}</td>
                                    <td><div style="font-weight: 600; color: #1e293b;">${room.room_name || room.activity || 'نشاط المسابقة'}</div></td>
                                    <td>${instName}</td>
                                    <td>${hostBadge}</td>
                                    <td>${getLanguageName(room.language)}</td>
                                    <td><span style="font-weight: bold; background: #f1f5f9; padding: 2px 7px; border-radius: 5px;">${playerCount}</span></td>
                                    <td>${maxPlayers}</td>
                                    <td>
                                        <span class="status-badge ${room.is_private ? 'status-active' : 'status-inactive'}">
                                            ${room.is_private ? 'خاصة' : 'عامة'}
                                        </span>
                                    </td>
                                    <td>
                                        <span class="status-badge ${room.is_active ? 'status-active' : 'status-inactive'}">
                                            ${room.is_active ? 'نشط' : 'غير نشط'}
                                        </span>
                                    </td>
                                    <td>
                                        <div class="table-actions">
                                            <button class="btn btn-primary" onclick="viewRoom('${room.room_code}')">
                                                <i class="fas fa-eye"></i> عرض
                                            </button>
                                            <button class="btn btn-info btn-sm" onclick="showRoomAnswers('${room.room_code}')">
                                                <i class="fas fa-list"></i> إجابات
                                            </button>
                                            <button class="btn btn-danger" onclick="deleteRoom('${room.room_code}')">
                                                <i class="fas fa-trash"></i> حذف
                                            </button>
                                        </div>
                                    </td>
                                </tr>
                            `}).join('')}
                        </tbody>
                    </table>
                </div>
            `;
            document.getElementById('rooms-table-container').innerHTML = html;
        }"""

if old_display_rooms in content:
    content = content.replace(old_display_rooms, new_display_rooms, 1)
    print("[OK] Updated displayRooms with host_name & institution columns")
else:
    print("[SKIP/WARN] displayRooms not matched verbatim")

# 7. Update searchRooms to search in host_name and institution
old_search_rooms = """            if (searchTerm) {
                filteredRooms = filteredRooms.filter(room =>
                    (room.room_name && room.room_name.toLowerCase().includes(searchTerm)) ||
                    (room.room_code && room.room_code.toLowerCase().includes(searchTerm))
                );
            }"""

new_search_rooms = """            if (searchTerm) {
                filteredRooms = filteredRooms.filter(room =>
                    (room.room_name && room.room_name.toLowerCase().includes(searchTerm)) ||
                    (room.room_code && room.room_code.toLowerCase().includes(searchTerm)) ||
                    (room.host_name && room.host_name.toLowerCase().includes(searchTerm)) ||
                    (room.institution && room.institution.toLowerCase().includes(searchTerm))
                );
            }"""

if old_search_rooms in content:
    content = content.replace(old_search_rooms, new_search_rooms, 1)
    print("[OK] Updated searchRooms to match host_name and institution")
else:
    print("[SKIP/WARN] searchRooms not matched verbatim")

# 8. Update viewRoom to show host_name and institution
old_view_room = """                const content = `
                    <div class="room-details">
                        <p><strong>كود الغرفة:</strong> ${room.room_code}</p>
                        <p><strong>اسم الغرفة:</strong> ${room.room_name || 'غير محدد'}</p>
                        <p><strong>اللغة:</strong> ${getLanguageName(room.language)}</p>"""

new_view_room = """                const content = `
                    <div class="room-details">
                        <p><strong>كود الغرفة:</strong> ${room.room_code}</p>
                        <p><strong>اسم الغرفة:</strong> ${room.room_name || 'غير محدد'}</p>
                        <p><strong>المؤسسة:</strong> ${room.institution || 'عام'}</p>
                        <p><strong>اسم المنشط:</strong> ${room.host_name || 'غير محدد'}</p>
                        <p><strong>اللغة:</strong> ${getLanguageName(room.language)}</p>"""

if old_view_room in content:
    content = content.replace(old_view_room, new_view_room, 1)
    print("[OK] Updated viewRoom to display host_name and institution")
else:
    print("[SKIP/WARN] viewRoom not matched verbatim")

# 9. Update clearFilters for institutions to reset filter-institutions-validity
old_clear_inst = """                case 'institutions':
                    document.getElementById('search-institutions').value = '';
                    document.getElementById('filter-institutions-type').value = '';
                    document.getElementById('filter-institutions-role').value = '';
                    displayInstitutions(currentData.institutions);
                    break;"""

new_clear_inst = """                case 'institutions':
                    document.getElementById('search-institutions').value = '';
                    document.getElementById('filter-institutions-type').value = '';
                    document.getElementById('filter-institutions-role').value = '';
                    if (document.getElementById('filter-institutions-validity')) {
                        document.getElementById('filter-institutions-validity').value = '';
                    }
                    displayInstitutions(currentData.institutions);
                    break;"""

if old_clear_inst in content:
    content = content.replace(old_clear_inst, new_clear_inst, 1)
    print("[OK] Updated clearFilters for institutions")
else:
    print("[SKIP/WARN] clearFilters not matched verbatim")

with open(admin_file, 'w', encoding='utf-8') as f:
    f.write(content)

print("[SUCCESS] Part 2 completed successfully!")
