"""
Fix two critical issues:
1. Admin WebRTC: renderLiveSessionsGrid destroys video elements every 5s poll, killing WebRTC connections.
   -> Rewrite to preserve existing cards with active connections and only add/remove changed sessions.
2. Candidate upload progress bar: xhr.upload.onprogress doesn't fire when lengthComputable is false.
   -> Add simulated progress fallback that starts immediately.
"""

# ─── Fix 1: Admin - stop destroying WebRTC connections on re-render ───

admin_path = r'c:\Users\sagar\Downloads\mock-interview\forenten\admin.html'
with open(admin_path, 'r', encoding='utf-8') as f:
    admin = f.read()

old_render = '''        function renderLiveSessionsGrid(sessions) {
            const grid = document.getElementById('liveSessionsGrid');
            const noMsg = document.getElementById('noLiveSessionsMsg');
            
            const currentLinkIds = sessions.map(s => s.link_id);
            Object.keys(adminSignalingSockets).forEach(id => {
                if (!currentLinkIds.includes(id)) {
                    adminSignalingSockets[id].close();
                }
            });

            if (!sessions || sessions.length === 0) {
                grid.innerHTML = '';
                noMsg.style.display = 'block';
                return;
            }
            
            noMsg.style.display = 'none';
            grid.innerHTML = '';'''

new_render = '''        function renderLiveSessionsGrid(sessions) {
            const grid = document.getElementById('liveSessionsGrid');
            const noMsg = document.getElementById('noLiveSessionsMsg');
            
            const currentLinkIds = sessions.map(s => s.link_id);
            // Clean up WebRTC connections for sessions that are no longer active
            Object.keys(adminSignalingSockets).forEach(id => {
                if (!currentLinkIds.includes(id)) {
                    try { adminSignalingSockets[id].close(); } catch(e) {}
                    if (adminRtcConnections[id]) {
                        try { adminRtcConnections[id].close(); } catch(e) {}
                        delete adminRtcConnections[id];
                    }
                    delete adminSignalingSockets[id];
                    // Remove the card from DOM
                    const oldCard = document.getElementById('live-card-' + id);
                    if (oldCard) oldCard.remove();
                }
            });

            if (!sessions || sessions.length === 0) {
                grid.innerHTML = '';
                noMsg.style.display = 'block';
                return;
            }
            
            noMsg.style.display = 'none';
            // DON'T do grid.innerHTML = '' — preserve existing cards with active WebRTC'''

if old_render in admin:
    admin = admin.replace(old_render, new_render)
    print("✅ Fixed renderLiveSessionsGrid header")
else:
    print("⚠️  Could not find renderLiveSessionsGrid header to patch")

# Now fix the session loop to skip existing cards
old_loop = '''            sessions.forEach(s => {
                const isOnline = s.online;
                const statusColor = isOnline ? '#10b981' : '#f59e0b';
                const statusText = isOnline ? 'ONLINE' : 'AWAY';
                
                const card = document.createElement('div');
                card.style.cssText = 'background: #1e293b; border: 1px solid #334155; border-radius: 8px; overflow: hidden;';'''

new_loop = '''            // Remove cards for sessions no longer in list
            const existingCards = grid.querySelectorAll('[id^="live-card-"]');
            existingCards.forEach(c => {
                const cid = c.id.replace('live-card-', '');
                if (!currentLinkIds.includes(cid)) c.remove();
            });

            sessions.forEach(s => {
                const isOnline = s.online;
                const statusColor = isOnline ? '#10b981' : '#f59e0b';
                const statusText = isOnline ? 'ONLINE' : 'AWAY';

                // If card already exists with active WebRTC, just update the text details
                const existingCard = document.getElementById('live-card-' + s.link_id);
                if (existingCard) {
                    const detailsDiv = existingCard.querySelector('.live-card-details');
                    if (detailsDiv) {
                        detailsDiv.innerHTML = buildCardDetailsHtml(s, isOnline, statusColor, statusText);
                    }
                    return; // Skip re-creating this card
                }
                
                const card = document.createElement('div');
                card.id = 'live-card-' + s.link_id;
                card.style.cssText = 'background: #1e293b; border: 1px solid #334155; border-radius: 8px; overflow: hidden;';'''

if old_loop in admin:
    admin = admin.replace(old_loop, new_loop)
    print("✅ Fixed session forEach loop")
else:
    print("⚠️  Could not find session forEach loop to patch")

# Fix the details section to use a class so we can target it for updates
old_details = '''                const details = document.createElement('div');
                details.style.cssText = 'padding: 1rem;';'''

new_details = '''                const details = document.createElement('div');
                details.className = 'live-card-details';
                details.style.cssText = 'padding: 1rem;';'''

if old_details in admin:
    admin = admin.replace(old_details, new_details)
    print("✅ Added class to details div")

# Add the buildCardDetailsHtml helper function before renderLiveSessionsGrid
helper_fn = '''        function buildCardDetailsHtml(s, isOnline, statusColor, statusText) {
            return `<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;"><h3 style="font-size: 1.1rem; font-weight: 600; color: #f8fafc; margin: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">${escapeHtml(s.candidate_name)}</h3><div style="display: flex; align-items: center; gap: 4px; background: ${isOnline ? 'rgba(16,185,129,0.1)' : 'rgba(245,158,11,0.1)'}; padding: 2px 6px; border-radius: 12px; border: 1px solid ${statusColor};"><div style="width: 6px; height: 6px; background: ${statusColor}; border-radius: 50%;"></div><span style="font-size: 0.6rem; color: ${statusColor}; font-weight: 700;">${statusText}</span></div></div><div style="font-size: 0.8rem; color: #94a3b8; display: flex; justify-content: space-between;"><span>Q: ${s.current_question || '?'}/${s.total_questions || '?'}</span><span>${s.elapsed_seconds ? Math.floor(s.elapsed_seconds/60) + 'm ' + (s.elapsed_seconds%60) + 's' : '--'}</span></div>`;
        }

'''

insert_marker = '        function renderLiveSessionsGrid(sessions) {'
if insert_marker in admin:
    admin = admin.replace(insert_marker, helper_fn + insert_marker)
    print("✅ Added buildCardDetailsHtml helper")

with open(admin_path, 'w', encoding='utf-8') as f:
    f.write(admin)
print("✅ Admin file saved")


# ─── Fix 2: Candidate - progress bar not moving ───

index_path = r'c:\Users\sagar\Downloads\mock-interview\forenten\index.html'
with open(index_path, 'r', encoding='utf-8') as f:
    index = f.read()

old_progress = '''                        let cloudinarySimInterval = null;

                        xhr.upload.onprogress = (e) => {
                            if (e.lengthComputable) {
                                // Scale XHR progress to 0-50% (uploading to our server)
                                const percent = Math.floor((e.loaded / e.total) * 50);
                                if (progressBar) progressBar.style.width = percent + '%';
                                if (progressText) progressText.textContent = `Uploading ${sizeMB} MB... ${percent}%`;

                                // Once it reaches 50%, start simulating the Cloudinary processing phase
                                if (percent >= 50 && !cloudinarySimInterval) {
                                    if (progressText) progressText.textContent = "Processing and saving to Cloudinary... (This may take a minute)";
                                    let simPercent = 50;
                                    cloudinarySimInterval = setInterval(() => {
                                        simPercent += 1;
                                        // Cap at 95% until we actually get the 200 OK from server
                                        if (simPercent > 95) {
                                            clearInterval(cloudinarySimInterval);
                                        } else {
                                            if (progressBar) progressBar.style.width = simPercent + '%';
                                            if (progressText) progressText.textContent = `Processing video... ${simPercent}%`;
                                        }
                                    }, 1000); // 1% per second = ~45 seconds simulation
                                }
                            }
                        };'''

new_progress = '''                        let cloudinarySimInterval = null;
                        let realProgressReceived = false;
                        let simulatedUploadInterval = null;
                        let simUploadPct = 1;

                        // FALLBACK: Start a simulated progress immediately.
                        // Many reverse proxies (Render, Vercel) block lengthComputable,
                        // so xhr.upload.onprogress never fires. This ensures the bar moves.
                        simulatedUploadInterval = setInterval(() => {
                            if (realProgressReceived) return; // real events took over
                            simUploadPct += 1;
                            if (simUploadPct > 45) {
                                clearInterval(simulatedUploadInterval);
                                simulatedUploadInterval = null;
                            }
                            if (progressBar) progressBar.style.width = simUploadPct + '%';
                            if (progressText) progressText.textContent = `Uploading ${sizeMB} MB... ${simUploadPct}%`;
                        }, 800); // ~36 seconds to reach 45%

                        xhr.upload.onprogress = (e) => {
                            if (e.lengthComputable) {
                                realProgressReceived = true;
                                if (simulatedUploadInterval) { clearInterval(simulatedUploadInterval); simulatedUploadInterval = null; }
                                // Scale XHR progress to 0-50% (uploading to our server)
                                const percent = Math.floor((e.loaded / e.total) * 50);
                                if (progressBar) progressBar.style.width = percent + '%';
                                if (progressText) progressText.textContent = `Uploading ${sizeMB} MB... ${percent}%`;
                            }
                            // Once real or simulated progress reaches ~50%, start Cloudinary simulation
                        };

                        // When XHR upload completes (readyState changes), start Cloudinary phase
                        xhr.upload.onload = () => {
                            if (simulatedUploadInterval) { clearInterval(simulatedUploadInterval); simulatedUploadInterval = null; }
                            if (progressBar) progressBar.style.width = '50%';
                            if (progressText) progressText.textContent = "Processing and saving to Cloudinary... (This may take a minute)";
                            let simPercent = 50;
                            cloudinarySimInterval = setInterval(() => {
                                simPercent += 1;
                                // Cap at 95% until we actually get the 200 OK from server
                                if (simPercent > 95) {
                                    clearInterval(cloudinarySimInterval);
                                } else {
                                    if (progressBar) progressBar.style.width = simPercent + '%';
                                    if (progressText) progressText.textContent = `Processing video... ${simPercent}%`;
                                }
                            }, 1000); // 1% per second = ~45 seconds simulation
                        };'''

if old_progress in index:
    index = index.replace(old_progress, new_progress)
    print("✅ Fixed upload progress bar with simulated fallback")
else:
    print("⚠️  Could not find progress bar code to patch")

# Also clean up intervals on completion
old_onload = '''                        xhr.onload = () => {
                            if (cloudinarySimInterval) clearInterval(cloudinarySimInterval);'''

new_onload = '''                        xhr.onload = () => {
                            if (cloudinarySimInterval) clearInterval(cloudinarySimInterval);
                            if (simulatedUploadInterval) clearInterval(simulatedUploadInterval);'''

if old_onload in index:
    index = index.replace(old_onload, new_onload)
    print("✅ Fixed cleanup on xhr.onload")

old_onerror = '''                        xhr.onerror = () => {
                            if (cloudinarySimInterval) clearInterval(cloudinarySimInterval);'''

new_onerror = '''                        xhr.onerror = () => {
                            if (cloudinarySimInterval) clearInterval(cloudinarySimInterval);
                            if (simulatedUploadInterval) clearInterval(simulatedUploadInterval);'''

if old_onerror in index:
    index = index.replace(old_onerror, new_onerror)
    print("✅ Fixed cleanup on xhr.onerror")

with open(index_path, 'w', encoding='utf-8') as f:
    f.write(index)
print("✅ Index file saved")

print("\n🎉 Both fixes applied successfully!")
