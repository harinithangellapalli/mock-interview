import re

filepath = r'c:\Users\sagar\Downloads\mock-interview\forenten\admin.html'
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the single HR Screening HTML block
old_single_html = '''                                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.6rem 1.25rem; padding: 0.75rem; background: var(--bg-input); border: 1px solid var(--border); border-radius: var(--radius-md);">
                                    <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer;">
                                        <input type="checkbox" id="askWorkMode" style="width: 17px; height: 17px; cursor: pointer; accent-color: var(--primary);">
                                        <span style="font-size: 0.85rem; color: var(--text-primary);">Work Mode <span style="color: var(--text-muted); font-size: 0.72rem;">(On-site / Remote / Hybrid)</span></span>
                                    </label>
                                    <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer;">
                                        <input type="checkbox" id="askPreferredLocation" style="width: 17px; height: 17px; cursor: pointer; accent-color: var(--primary);">
                                        <span style="font-size: 0.85rem; color: var(--text-primary);">Preferred Location</span>
                                    </label>
                                    <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer;">
                                        <input type="checkbox" id="askCurrentLocation" style="width: 17px; height: 17px; cursor: pointer; accent-color: var(--primary);">
                                        <span style="font-size: 0.85rem; color: var(--text-primary);">Current Location</span>
                                    </label>
                                    <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer;">
                                        <input type="checkbox" id="askBond" style="width: 17px; height: 17px; cursor: pointer; accent-color: var(--primary);">
                                        <span style="font-size: 0.85rem; color: var(--text-primary);">Bond / Notice Period</span>
                                    </label>
                                </div>'''

new_single_html = '''                                <div style="display: flex; flex-direction: column; gap: 0.8rem; padding: 1rem; background: var(--bg-input); border: 1px solid var(--border); border-radius: var(--radius-md);">
                                    <div>
                                        <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer; margin-bottom: 0.5rem;">
                                            <input type="checkbox" id="askWorkMode" onchange="document.getElementById('workModeOptions').style.display = this.checked ? 'flex' : 'none';" style="width: 17px; height: 17px; accent-color: var(--primary);">
                                            <span style="font-size: 0.9rem; font-weight: 500; color: var(--text-primary);">Work Mode</span>
                                        </label>
                                        <div id="workModeOptions" style="display: none; gap: 1rem; margin-left: 1.8rem;">
                                            <label style="display: flex; align-items: center; gap: 0.3rem; cursor: pointer;"><input type="radio" name="workModeType" value="On-site" checked> <span style="font-size: 0.85rem;">On-site</span></label>
                                            <label style="display: flex; align-items: center; gap: 0.3rem; cursor: pointer;"><input type="radio" name="workModeType" value="Remote"> <span style="font-size: 0.85rem;">Remote</span></label>
                                            <label style="display: flex; align-items: center; gap: 0.3rem; cursor: pointer;"><input type="radio" name="workModeType" value="Hybrid"> <span style="font-size: 0.85rem;">Hybrid</span></label>
                                        </div>
                                    </div>
                                    <div>
                                        <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer; margin-bottom: 0.5rem;">
                                            <input type="checkbox" id="askLocation" onchange="document.getElementById('locationOptions').style.display = this.checked ? 'flex' : 'none';" style="width: 17px; height: 17px; accent-color: var(--primary);">
                                            <span style="font-size: 0.9rem; font-weight: 500; color: var(--text-primary);">Location</span>
                                        </label>
                                        <div id="locationOptions" style="display: none; gap: 1rem; margin-left: 1.8rem;">
                                            <label style="display: flex; align-items: center; gap: 0.3rem; cursor: pointer;"><input type="radio" name="locationType" value="Current" checked> <span style="font-size: 0.85rem;">Current Location</span></label>
                                            <label style="display: flex; align-items: center; gap: 0.3rem; cursor: pointer;"><input type="radio" name="locationType" value="Preferred"> <span style="font-size: 0.85rem;">Preferred Location</span></label>
                                        </div>
                                    </div>
                                    <div>
                                        <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer;">
                                            <input type="checkbox" id="askBond" style="width: 17px; height: 17px; accent-color: var(--primary);">
                                            <span style="font-size: 0.9rem; font-weight: 500; color: var(--text-primary);">Bond / Notice Period</span>
                                        </label>
                                    </div>
                                </div>'''

content = content.replace(old_single_html, new_single_html)

# Replace the bulk HR Screening HTML block
old_bulk_html = '''                                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.6rem 1.25rem; padding: 0.75rem; background: var(--bg-input); border: 1px solid var(--border); border-radius: var(--radius-md);">
                                    <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer;">
                                        <input type="checkbox" id="bulkAskWorkMode" style="width: 17px; height: 17px; cursor: pointer; accent-color: var(--primary);">
                                        <span style="font-size: 0.85rem; color: var(--text-primary);">Work Mode</span>
                                    </label>
                                    <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer;">
                                        <input type="checkbox" id="bulkAskPreferredLocation" style="width: 17px; height: 17px; cursor: pointer; accent-color: var(--primary);">
                                        <span style="font-size: 0.85rem; color: var(--text-primary);">Preferred Location</span>
                                    </label>
                                    <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer;">
                                        <input type="checkbox" id="bulkAskCurrentLocation" style="width: 17px; height: 17px; cursor: pointer; accent-color: var(--primary);">
                                        <span style="font-size: 0.85rem; color: var(--text-primary);">Current Location</span>
                                    </label>
                                    <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer;">
                                        <input type="checkbox" id="bulkAskBond" style="width: 17px; height: 17px; cursor: pointer; accent-color: var(--primary);">
                                        <span style="font-size: 0.85rem; color: var(--text-primary);">Bond / Notice Period</span>
                                    </label>
                                </div>'''

new_bulk_html = '''                                <div style="display: flex; flex-direction: column; gap: 0.8rem; padding: 1rem; background: var(--bg-input); border: 1px solid var(--border); border-radius: var(--radius-md);">
                                    <div>
                                        <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer; margin-bottom: 0.5rem;">
                                            <input type="checkbox" id="bulkAskWorkMode" onchange="document.getElementById('bulkWorkModeOptions').style.display = this.checked ? 'flex' : 'none';" style="width: 17px; height: 17px; accent-color: var(--primary);">
                                            <span style="font-size: 0.9rem; font-weight: 500; color: var(--text-primary);">Work Mode</span>
                                        </label>
                                        <div id="bulkWorkModeOptions" style="display: none; gap: 1rem; margin-left: 1.8rem;">
                                            <label style="display: flex; align-items: center; gap: 0.3rem; cursor: pointer;"><input type="radio" name="bulkWorkModeType" value="On-site" checked> <span style="font-size: 0.85rem;">On-site</span></label>
                                            <label style="display: flex; align-items: center; gap: 0.3rem; cursor: pointer;"><input type="radio" name="bulkWorkModeType" value="Remote"> <span style="font-size: 0.85rem;">Remote</span></label>
                                            <label style="display: flex; align-items: center; gap: 0.3rem; cursor: pointer;"><input type="radio" name="bulkWorkModeType" value="Hybrid"> <span style="font-size: 0.85rem;">Hybrid</span></label>
                                        </div>
                                    </div>
                                    <div>
                                        <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer; margin-bottom: 0.5rem;">
                                            <input type="checkbox" id="bulkAskLocation" onchange="document.getElementById('bulkLocationOptions').style.display = this.checked ? 'flex' : 'none';" style="width: 17px; height: 17px; accent-color: var(--primary);">
                                            <span style="font-size: 0.9rem; font-weight: 500; color: var(--text-primary);">Location</span>
                                        </label>
                                        <div id="bulkLocationOptions" style="display: none; gap: 1rem; margin-left: 1.8rem;">
                                            <label style="display: flex; align-items: center; gap: 0.3rem; cursor: pointer;"><input type="radio" name="bulkLocationType" value="Current" checked> <span style="font-size: 0.85rem;">Current Location</span></label>
                                            <label style="display: flex; align-items: center; gap: 0.3rem; cursor: pointer;"><input type="radio" name="bulkLocationType" value="Preferred"> <span style="font-size: 0.85rem;">Preferred Location</span></label>
                                        </div>
                                    </div>
                                    <div>
                                        <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer;">
                                            <input type="checkbox" id="bulkAskBond" style="width: 17px; height: 17px; accent-color: var(--primary);">
                                            <span style="font-size: 0.9rem; font-weight: 500; color: var(--text-primary);">Bond / Notice Period</span>
                                        </label>
                                    </div>
                                </div>'''

content = content.replace(old_bulk_html, new_bulk_html)

# Replace JS logic in createSession
old_js_single = '''            // HR Screening Preferences
            const hrScreening = {
                ask_work_mode: document.getElementById('askWorkMode').checked,
                ask_preferred_location: document.getElementById('askPreferredLocation').checked,
                ask_current_location: document.getElementById('askCurrentLocation').checked,
                ask_bond: document.getElementById('askBond').checked
            };'''

new_js_single = '''            // HR Screening Preferences
            const hrScreening = {
                work_mode: document.getElementById('askWorkMode').checked ? document.querySelector('input[name="workModeType"]:checked').value : "",
                location: document.getElementById('askLocation').checked ? document.querySelector('input[name="locationType"]:checked').value : "",
                ask_bond: document.getElementById('askBond').checked
            };'''

content = content.replace(old_js_single, new_js_single)

# Replace JS reset in createSession
old_js_single_reset = '''                    document.getElementById('askWorkMode').checked = false;
                    document.getElementById('askPreferredLocation').checked = false;
                    document.getElementById('askCurrentLocation').checked = false;
                    document.getElementById('askBond').checked = false;'''

new_js_single_reset = '''                    document.getElementById('askWorkMode').checked = false;
                    document.getElementById('askLocation').checked = false;
                    document.getElementById('askBond').checked = false;
                    document.getElementById('workModeOptions').style.display = 'none';
                    document.getElementById('locationOptions').style.display = 'none';'''

content = content.replace(old_js_single_reset, new_js_single_reset)

# Replace JS logic in bulkSession
old_js_bulk = '''            // HR Screening Preferences (Bulk)
            const hrScreening = {
                ask_work_mode: document.getElementById('bulkAskWorkMode').checked,
                ask_preferred_location: document.getElementById('bulkAskPreferredLocation').checked,
                ask_current_location: document.getElementById('bulkAskCurrentLocation').checked,
                ask_bond: document.getElementById('bulkAskBond').checked
            };'''

new_js_bulk = '''            // HR Screening Preferences (Bulk)
            const hrScreening = {
                work_mode: document.getElementById('bulkAskWorkMode').checked ? document.querySelector('input[name="bulkWorkModeType"]:checked').value : "",
                location: document.getElementById('bulkAskLocation').checked ? document.querySelector('input[name="bulkLocationType"]:checked').value : "",
                ask_bond: document.getElementById('bulkAskBond').checked
            };'''

content = content.replace(old_js_bulk, new_js_bulk)

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated admin.html successfully.")
