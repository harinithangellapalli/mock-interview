import re

filepath = r'c:\Users\sagar\Downloads\mock-interview\forenten\admin.html'
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update login function logic
old_login_logic = '''                if (response.ok) {
                    const data = await response.json();
                    adminId = data.admin_id;
                    adminEmail = data.email || "";
                    const adminName = data.username || username;
                    
                    // Persist session
                    sessionStorage.setItem('adminId', adminId);
                    sessionStorage.setItem('adminEmail', adminEmail);
                    sessionStorage.setItem('adminName', adminName);'''

new_login_logic = '''                if (response.ok) {
                    const data = await response.json();
                    
                    if (data.status === 'expired') {
                        errorDiv.textContent = data.message || "Your subscription has expired.";
                        errorDiv.classList.remove('hidden');
                        loginBtn.disabled = false;
                        loginBtn.innerHTML = 'Sign in to Dashboard';
                        return;
                    }
                    
                    adminId = data.admin_id || data.master_id;
                    adminEmail = data.email || "";
                    const adminName = data.username || username;
                    const role = data.role || "tenant";
                    const plan = data.subscription_plan || "trial";
                    
                    // Persist session
                    sessionStorage.setItem('adminId', adminId);
                    sessionStorage.setItem('adminEmail', adminEmail);
                    sessionStorage.setItem('adminName', adminName);
                    sessionStorage.setItem('adminRole', role);
                    sessionStorage.setItem('subscriptionPlan', plan);'''
                    
content = content.replace(old_login_logic, new_login_logic)

# 2. Update dashboard transition to handle master and plan logic
old_transition = '''                    setTimeout(() => {
                        document.getElementById('loginSection').classList.add('hidden');
                        document.getElementById('dashboardSection').classList.remove('hidden');
                        document.body.classList.add('dashboard-active'); // Enable full-screen layout
                        loadDashboardSessions();
                        loadDashboardStats(); // Task 8
                    }, 300);'''

new_transition = '''                    setTimeout(() => {
                        document.getElementById('loginSection').classList.add('hidden');
                        document.getElementById('dashboardSection').classList.remove('hidden');
                        document.body.classList.add('dashboard-active'); // Enable full-screen layout
                        
                        if (role === 'master') {
                            // Hide standard tenant tabs
                            document.querySelector('.tab-container').style.display = 'none';
                            // Show Master Dashboard
                            document.getElementById('masterDashboardSection').classList.remove('hidden');
                            document.getElementById('singleSection').classList.add('hidden');
                            loadMasterTenants();
                        } else {
                            if (plan === 'basic' || plan === 'trial') {
                                // Basic plan cannot access bulk tab
                                document.getElementById('bulkTabBtn').style.display = 'none';
                            }
                            loadDashboardSessions();
                            loadDashboardStats(); // Task 8
                        }
                    }, 300);'''

content = content.replace(old_transition, new_transition)

# 3. Add Master Dashboard HTML inside #dashboardSection
# Find the start of #dashboardSection
master_html = '''
            <!-- MASTER DASHBOARD SECTION -->
            <div id="masterDashboardSection" class="hidden" style="margin-top: 2rem;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem;">
                    <h2>Master Dashboard - Tenant Subscriptions</h2>
                    <button onclick="showCreateTenantModal()" style="background: var(--primary); color: white; padding: 0.5rem 1rem; border: none; border-radius: var(--radius-md); cursor: pointer;">
                        + Create Tenant
                    </button>
                </div>
                
                <div class="table-container">
                    <table class="session-table" id="masterTenantsTable">
                        <thead>
                            <tr>
                                <th>Username</th>
                                <th>Email</th>
                                <th>Plan</th>
                                <th>Status</th>
                                <th>Expiry Date</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody id="masterTenantsBody">
                            <tr><td colspan="6" style="text-align: center;">Loading tenants...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
            
            <!-- MASTER CREATE TENANT MODAL -->
            <div id="createTenantModal" class="modal hidden">
                <div class="modal-content" style="max-width: 500px;">
                    <h3>Create New Tenant</h3>
                    <div class="form-group" style="margin-top: 1rem;">
                        <label>Username</label>
                        <input type="text" id="tenantUsername" class="input-field" placeholder="company_admin">
                    </div>
                    <div class="form-group">
                        <label>Password</label>
                        <input type="password" id="tenantPassword" class="input-field" placeholder="Password">
                    </div>
                    <div class="form-group">
                        <label>Email</label>
                        <input type="email" id="tenantEmail" class="input-field" placeholder="admin@company.com">
                    </div>
                    <div class="form-group">
                        <label>Subscription Plan</label>
                        <select id="tenantPlan" class="input-field">
                            <option value="trial">15 Days Free Trial</option>
                            <option value="basic">Basic (Single Interviews)</option>
                            <option value="advance">Advance (All Features)</option>
                        </select>
                    </div>
                    <div style="display: flex; gap: 1rem; margin-top: 1.5rem; justify-content: flex-end;">
                        <button onclick="document.getElementById('createTenantModal').classList.add('hidden')" style="padding: 0.5rem 1rem; border: 1px solid var(--border); border-radius: var(--radius-md); background: white; cursor: pointer;">Cancel</button>
                        <button onclick="submitCreateTenant()" style="padding: 0.5rem 1rem; background: var(--primary); color: white; border: none; border-radius: var(--radius-md); cursor: pointer;">Create</button>
                    </div>
                </div>
            </div>
            
            <!-- MASTER UPDATE TENANT MODAL -->
            <div id="updateTenantModal" class="modal hidden">
                <div class="modal-content" style="max-width: 500px;">
                    <h3>Update Tenant Subscription</h3>
                    <input type="hidden" id="updateTenantId">
                    <div class="form-group" style="margin-top: 1rem;">
                        <label>Subscription Plan</label>
                        <select id="updateTenantPlan" class="input-field">
                            <option value="trial">15 Days Free Trial</option>
                            <option value="basic">Basic (Single Interviews)</option>
                            <option value="advance">Advance (All Features)</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Extend Expiry (Days)</label>
                        <input type="number" id="updateTenantDays" class="input-field" value="0" min="0" placeholder="Add days to subscription">
                        <small style="color: var(--text-muted); margin-top: 0.25rem; display: block;">Leave as 0 to keep current expiry.</small>
                    </div>
                    <div style="display: flex; gap: 1rem; margin-top: 1.5rem; justify-content: flex-end;">
                        <button onclick="document.getElementById('updateTenantModal').classList.add('hidden')" style="padding: 0.5rem 1rem; border: 1px solid var(--border); border-radius: var(--radius-md); background: white; cursor: pointer;">Cancel</button>
                        <button onclick="submitUpdateTenant()" style="padding: 0.5rem 1rem; background: var(--primary); color: white; border: none; border-radius: var(--radius-md); cursor: pointer;">Update</button>
                    </div>
                </div>
            </div>
'''
# We will insert this right after `<div id="dashboardSection" class="hidden">`
content = content.replace('<div id="dashboardSection" class="hidden">', '<div id="dashboardSection" class="hidden">' + master_html)

# 4. Add Javascript for Master functions
master_js = '''
        // ==========================================
        // MASTER ADMIN SUBSCRIPTION LOGIC
        // ==========================================
        
        async function loadMasterTenants() {
            try {
                const response = await fetch(`${API_BASE}/master/tenants?master_id=${adminId}`);
                if (!response.ok) throw new Error("Failed to load tenants");
                const data = await response.json();
                
                const tbody = document.getElementById('masterTenantsBody');
                tbody.innerHTML = '';
                
                if (data.data.length === 0) {
                    tbody.innerHTML = '<tr><td colspan="6" style="text-align: center;">No tenants found.</td></tr>';
                    return;
                }
                
                data.data.forEach(t => {
                    const statusColor = t.is_expired ? 'var(--danger)' : 'var(--success)';
                    const statusText = t.is_expired ? 'Expired' : 'Active';
                    const expiry = t.subscription_expiry ? new Date(t.subscription_expiry).toLocaleDateString() : 'None';
                    
                    const tr = document.createElement('tr');
                    tr.innerHTML = `
                        <td><strong>${t.username}</strong></td>
                        <td>${t.email}</td>
                        <td><span style="background: var(--bg-hover); padding: 0.2rem 0.6rem; border-radius: 12px; font-size: 0.85rem;">${t.subscription_plan.toUpperCase()}</span></td>
                        <td><span style="color: ${statusColor}; font-weight: 500;">${statusText}</span></td>
                        <td>${expiry}</td>
                        <td>
                            <button onclick="showUpdateTenantModal('${t.id}', '${t.subscription_plan}')" class="btn-secondary" style="padding: 0.3rem 0.6rem; font-size: 0.85rem;">Manage</button>
                        </td>
                    `;
                    tbody.appendChild(tr);
                });
            } catch (err) {
                console.error(err);
            }
        }
        
        function showCreateTenantModal() {
            document.getElementById('tenantUsername').value = '';
            document.getElementById('tenantPassword').value = '';
            document.getElementById('tenantEmail').value = '';
            document.getElementById('tenantPlan').value = 'trial';
            document.getElementById('createTenantModal').classList.remove('hidden');
        }
        
        async function submitCreateTenant() {
            const username = document.getElementById('tenantUsername').value.trim();
            const password = document.getElementById('tenantPassword').value;
            const email = document.getElementById('tenantEmail').value.trim();
            const plan = document.getElementById('tenantPlan').value;
            
            if (!username || !password || !email) return alert("Please fill all fields");
            
            try {
                const response = await fetch(`${API_BASE}/master/tenants?master_id=${adminId}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ username, password, email, subscription_plan: plan })
                });
                
                if (!response.ok) throw new Error("Creation failed");
                document.getElementById('createTenantModal').classList.add('hidden');
                loadMasterTenants();
            } catch (err) {
                alert("Error creating tenant");
            }
        }
        
        function showUpdateTenantModal(id, currentPlan) {
            document.getElementById('updateTenantId').value = id;
            document.getElementById('updateTenantPlan').value = currentPlan;
            document.getElementById('updateTenantDays').value = '0';
            document.getElementById('updateTenantModal').classList.remove('hidden');
        }
        
        async function submitUpdateTenant() {
            const id = document.getElementById('updateTenantId').value;
            const plan = document.getElementById('updateTenantPlan').value;
            const days = parseInt(document.getElementById('updateTenantDays').value) || 0;
            
            try {
                const response = await fetch(`${API_BASE}/master/tenants/${id}?master_id=${adminId}`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ subscription_plan: plan, add_days: days })
                });
                
                if (!response.ok) throw new Error("Update failed");
                document.getElementById('updateTenantModal').classList.add('hidden');
                loadMasterTenants();
            } catch (err) {
                alert("Error updating tenant");
            }
        }
'''

content = content.replace('</script>\n</body>', master_js + '\n</script>\n</body>')


with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated frontend UI for Master and subscriptions.")
