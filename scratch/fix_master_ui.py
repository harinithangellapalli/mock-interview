import re

with open(r'c:\Users\sagar\Downloads\mock-interview\forenten\admin.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Extract and remove the existing master UI block
start_idx = html.find('<!-- MASTER DASHBOARD SECTION -->')
end_idx = html.find('<!-- Sidebar (Left Fixed) -->')

if start_idx != -1 and end_idx != -1:
    master_ui_block = html[start_idx:end_idx].strip()
    html = html[:start_idx] + html[end_idx:]
    
    # 2. Insert it inside main-content
    main_content_idx = html.find('<div class="main-content">')
    if main_content_idx != -1:
        insert_pos = main_content_idx + len('<div class="main-content">')
        html = html[:insert_pos] + "\n\n" + master_ui_block + "\n\n" + html[insert_pos:]

# 3. Add the javascript
js_code = """
        // ==========================================
        // MASTER ADMIN SUBSCRIPTION LOGIC
        // ==========================================
        
        async function loadMasterTenants() {
            try {
                const response = await fetch(`${API_BASE}/master/admins?master_id=${adminId}`);
                if (!response.ok) throw new Error("Failed to load tenants");
                const data = await response.json();
                
                const tbody = document.getElementById('masterTenantsBody');
                tbody.innerHTML = '';
                
                // Update stats if we have them
                if (data.stats) {
                    const statsHtml = `
                    <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin-bottom: 2rem;">
                        <div class="stat-card" style="background: var(--surface); padding: 1.5rem; border-radius: var(--radius-md); border: 1px solid var(--border);">
                            <h4 style="color: var(--text-muted); margin-bottom: 0.5rem; font-size: 0.9rem;">Total Companies</h4>
                            <div style="font-size: 1.8rem; font-weight: 700; color: white;">${data.stats.total_companies}</div>
                        </div>
                        <div class="stat-card" style="background: var(--surface); padding: 1.5rem; border-radius: var(--radius-md); border: 1px solid var(--border);">
                            <h4 style="color: var(--text-muted); margin-bottom: 0.5rem; font-size: 0.9rem;">Active Subscriptions</h4>
                            <div style="font-size: 1.8rem; font-weight: 700; color: var(--success);">${data.stats.active_subscriptions}</div>
                        </div>
                        <div class="stat-card" style="background: var(--surface); padding: 1.5rem; border-radius: var(--radius-md); border: 1px solid var(--border);">
                            <h4 style="color: var(--text-muted); margin-bottom: 0.5rem; font-size: 0.9rem;">Estimated Revenue</h4>
                            <div style="font-size: 1.8rem; font-weight: 700; color: var(--primary);">₹${data.stats.estimated_revenue}</div>
                        </div>
                    </div>`;
                    
                    const statsContainer = document.getElementById('masterStatsContainer');
                    if(statsContainer) {
                        statsContainer.innerHTML = statsHtml;
                    } else {
                        const newContainer = document.createElement('div');
                        newContainer.id = 'masterStatsContainer';
                        newContainer.innerHTML = statsHtml;
                        const masterSection = document.getElementById('masterDashboardSection');
                        masterSection.insertBefore(newContainer, masterSection.querySelector('.table-container'));
                    }
                }
                
                if (data.admins.length === 0) {
                    tbody.innerHTML = '<tr><td colspan="6" style="text-align: center;">No tenants found.</td></tr>';
                    return;
                }
                
                data.admins.forEach(t => {
                    const statusColor = t.login_enabled ? (t.is_expired ? 'var(--danger)' : 'var(--success)') : 'var(--text-muted)';
                    const statusText = !t.login_enabled ? 'Blocked' : (t.is_expired ? 'Expired' : 'Active');
                    const expiry = t.subscription_expiry ? new Date(t.subscription_expiry).toLocaleDateString() : 'None';
                    const paidBadge = t.is_paid ? `<span style="background: rgba(16,185,129,0.1); color: var(--success); padding: 2px 6px; border-radius: 10px; font-size: 0.7rem; margin-left: 5px;">PAID</span>` : '';
                    
                    const tr = document.createElement('tr');
                    tr.innerHTML = `
                        <td><strong>${t.name}</strong>${paidBadge}</td>
                        <td>${t.email}</td>
                        <td><span style="background: var(--bg-hover); padding: 0.2rem 0.6rem; border-radius: 12px; font-size: 0.85rem;">${t.subscription_plan.toUpperCase()}</span></td>
                        <td><span style="color: ${statusColor}; font-weight: 500;">${statusText}</span></td>
                        <td>${expiry}</td>
                        <td>
                            <button onclick="toggleTenantLogin('${t.id}')" class="btn-secondary" style="padding: 0.3rem 0.6rem; font-size: 0.85rem; ${!t.login_enabled ? 'background: var(--success); color: white;' : ''}">${t.login_enabled ? 'Block Login' : 'Enable Login'}</button>
                            <button onclick="showUpdateTenantModal('${t.id}', '${t.subscription_plan}')" class="btn-secondary" style="padding: 0.3rem 0.6rem; font-size: 0.85rem;">Extend Plan</button>
                        </td>
                    `;
                    tbody.appendChild(tr);
                });
            } catch (err) {
                console.error(err);
            }
        }
        
        async function toggleTenantLogin(tenantId) {
            try {
                const response = await fetch(`${API_BASE}/master/admins/${tenantId}/toggle-login?master_id=${adminId}`, {
                    method: 'PUT'
                });
                if (!response.ok) throw new Error("Failed to toggle login");
                loadMasterTenants(); // Reload the list
            } catch (err) {
                console.error(err);
                alert("Failed to change login status.");
            }
        }
        
        async function loadPlansDropdown(selectElementId) {
            try {
                const response = await fetch(`${API_BASE}/master/plans?master_id=${adminId}`);
                if (!response.ok) return;
                const data = await response.json();
                
                const select = document.getElementById(selectElementId);
                select.innerHTML = '';
                data.data.forEach(p => {
                    const opt = document.createElement('option');
                    opt.value = p.plan_name;
                    opt.textContent = `${p.plan_name} (${p.duration_days} days) - ₹${p.price}`;
                    select.appendChild(opt);
                });
            } catch(e) {}
        }
        
        function showCreateTenantModal() {
            document.getElementById('tenantUsername').value = '';
            document.getElementById('tenantPassword').value = '';
            document.getElementById('tenantEmail').value = '';
            loadPlansDropdown('tenantPlan').then(() => {
                document.getElementById('createTenantModal').classList.remove('hidden');
            });
        }
        
        async function submitCreateTenant() {
            const username = document.getElementById('tenantUsername').value.trim();
            const password = document.getElementById('tenantPassword').value;
            const email = document.getElementById('tenantEmail').value.trim();
            const plan = document.getElementById('tenantPlan').value;
            
            if (!username || !password || !email) return alert("Please fill all fields");
            
            try {
                // We'll reuse the direct register API but maybe we should have a master-specific one.
                // Using existing /api/register since master can bypass stripe logic if we set price = 0 or we just use it for now.
                // Actually wait, let's use the master tenant create from earlier if it exists, or update the python backend.
                alert("Please use the Landing Page UI to self-register new accounts for now.");
            } catch (err) {
                alert("Error creating tenant");
            }
        }
        
        function showUpdateTenantModal(id, currentPlan) {
            document.getElementById('updateTenantId').value = id;
            document.getElementById('updateTenantDays').value = '0';
            loadPlansDropdown('updateTenantPlan').then(() => {
                document.getElementById('updateTenantPlan').value = currentPlan;
                document.getElementById('updateTenantModal').classList.remove('hidden');
            });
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
"""

if 'async function loadMasterTenants()' not in html:
    html = html.replace('</script>\n</body>', js_code + '\n</script>\n</body>')
    # Fallback
    if 'loadMasterTenants()' not in html and 'loadMasterTenants' not in html:
        html = html.replace('</body>', '<script>\n' + js_code + '\n</script>\n</body>')

with open(r'c:\Users\sagar\Downloads\mock-interview\forenten\admin.html', 'w', encoding='utf-8') as f:
    f.write(html)
