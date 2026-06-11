path = r'c:\Users\sagar\Downloads\mock-interview\forenten\admin.html'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Fix login function calls
content = content.replace('fetchSessions();', 'loadDashboardSessions();')
content = content.replace('fetchStats();', 'loadDashboardStats();')

# 2. Fix showDashboard to switchView
old_hook = '''        const originalShowDashboard = showDashboard;
        showDashboard = function() {
            if (typeof originalShowDashboard === 'function') originalShowDashboard();
            fetchOngoingInterviews();
        }'''
        
new_hook = '''        const originalSwitchView = switchView;
        switchView = function(viewId) {
            if (typeof originalSwitchView === 'function') originalSwitchView(viewId);
            if (viewId === 'overview') fetchOngoingInterviews();
        }'''

if old_hook in content:
    content = content.replace(old_hook, new_hook)
else:
    # Handle slight variations in spacing
    import re
    content = re.sub(r'const originalShowDashboard = showDashboard;[\s\S]*?fetchOngoingInterviews\(\);\s*\}', new_hook, content)

# 3. Remove authToken from fetchOngoingInterviews
old_fetch = '''const response = await fetch(API_BASE + '/admin/ongoing-interviews?admin_id=' + adminId, {
                    headers: { 'Authorization': 'Bearer ' + authToken }
                });'''
new_fetch = '''const response = await fetch(API_BASE + '/admin/ongoing-interviews?admin_id=' + adminId);'''

if old_fetch in content:
    content = content.replace(old_fetch, new_fetch)
else:
    import re
    content = re.sub(r'const response = await fetch\(API_BASE \+ ''/admin/ongoing-interviews\?admin_id='' \+ adminId,\s*\{\s*headers:\s*\{\s*''Authorization'':\s*''Bearer '' \+ authToken\s*\}\s*\}\);', new_fetch, content)


with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
