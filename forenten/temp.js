
    // FULL SESSION RECORDING LOGIC
    let fullSessionRecorder = null;
    let fullSessionChunks = [];

    function announceCandidateMediaReady() {
        const params = new URLSearchParams(window.location.search);
        const sessionId = params.get('session_id') || params.get('session');
        if (!sessionId) return;

        if (typeof startLiveHeartbeat === 'function') startLiveHeartbeat(sessionId);
        if (typeof startWebRTCSignaling === 'function') startWebRTCSignaling(sessionId);
        if (typeof notifyCandidateMediaReady === 'function') notifyCandidateMediaReady();
    }

    async function startCameraManual() {
        document.getElementById('cameraFallbackBtn').style.display = 'none';
        document.getElementById('cameraLoading').textContent = "Requesting access...";
        try {
            const stream = await navigator.mediaDevices.getUserMedia({
                video: { width: { ideal: 640 }, height: { ideal: 480 }, frameRate: { ideal: 15, max: 24 } },
                audio: true
            });
            window.mediaStream = stream;

            const videoPreview = document.getElementById('videoPreview');
            videoPreview.srcObject = stream;
            videoPreview.muted = true;
            await videoPreview.play();

            document.getElementById('cameraLoading').style.display = 'none';
            // Start recording now that we have the stream
            startFullSessionRecording();
        } catch (e) {
            console.error("Manual camera start failed:", e);
            document.getElementById('cameraLoading').textContent = "Camera access denied.";
            document.getElementById('cameraFallbackBtn').style.display = 'block'; // Show button again
            alert("Could not access camera: " + e.message);
        }
    }

    async function startFullSessionRecording() {
        console.log("Initializing full session recording...");
        const fallbackBtn = document.getElementById('cameraFallbackBtn');
        const loadingText = document.getElementById('cameraLoading');

        if (window.mediaStream && window.mediaStream.active && fullSessionRecorder && fullSessionRecorder.state === 'recording') {
            announceCandidateMediaReady();
            return true;
        }

        // Cleanup test video to prevent conflicts
        const testVideo = document.getElementById('testVideo');
        if (testVideo) {
            testVideo.srcObject = null;
        }

        try {
            let stream = window.mediaStream;

            // Explicit check: if no stream or inactive, get a new one
            if (!stream || !stream.active || stream.getVideoTracks().length === 0) {
                console.log("Getting new stream for full session recording...");
                try {
                    // FIX #1: Use constrained resolution (640x480) to reduce GPU load and improve performance
                    stream = await navigator.mediaDevices.getUserMedia({
                        video: { width: { ideal: 640 }, height: { ideal: 480 }, frameRate: { ideal: 15, max: 24 } },
                        audio: true
                    });
                    window.mediaStream = stream;
                } catch (e) {
                    console.error("Camera access failed:", e);
                    // Show fallback button if auto-start fails
                    if (fallbackBtn) fallbackBtn.style.display = 'block';
                    if (loadingText) loadingText.textContent = "Camera access needed";
                    return false; // FAILED
                }
            }

            // Connect stream to video preview immediately
            const videoPreview = document.getElementById('videoPreview');
            if (videoPreview) {
                videoPreview.srcObject = stream;
                videoPreview.muted = true; // Mute local playback to avoid feedback

                // Use event listener for safer playback
                videoPreview.onloadedmetadata = async () => {
                    try {
                        await videoPreview.play();
                        if (fallbackBtn) fallbackBtn.style.display = 'none';
                        if (loadingText) loadingText.style.display = 'none';
                    } catch (e) {
                        console.error("Preview play failed:", e);
                    }
                };

                await videoPreview.play().catch(e => console.error("Preview play failed:", e));

                if (fallbackBtn) fallbackBtn.style.display = 'none';
                if (loadingText) loadingText.style.display = 'none';

                // START FACE DETECTION
                startFaceDetection(videoPreview);
                startBackgroundNoiseMonitor(stream);
                announceCandidateMediaReady();

            } else {
                console.error("Video preview element not found!");
                announceCandidateMediaReady();
            }

            if (window.recordVideo !== false) {
                // Re-initialize recorder — FIX #3: Cap bitrate to 500kbps to drastically reduce upload size
                let options = { videoBitsPerSecond: 500000, audioBitsPerSecond: 64000 };
                if (MediaRecorder.isTypeSupported('video/webm;codecs=vp8,opus')) {
                    options.mimeType = 'video/webm;codecs=vp8,opus';
                } else if (MediaRecorder.isTypeSupported('video/webm')) {
                    options.mimeType = 'video/webm';
                }
                
                fullSessionRecorder = new MediaRecorder(stream, options);
                fullSessionChunks = [];

                fullSessionRecorder.ondataavailable = e => {
                    if (e.data.size > 0) fullSessionChunks.push(e.data);
                };

                // Start recording — collect chunks every 2s instead of 1s to reduce overhead
                fullSessionRecorder.start(2000);
                console.log("Full session recording STARTED ✅");
            } else {
                console.log("Full session recording skipped (record_video=false) 🛑");
            }
            announceCandidateMediaReady();
            return true; // SUCCESS

        } catch (err) {
            console.error("Error starting full session recording:", err);
            if (fallbackBtn) fallbackBtn.style.display = 'block';
            return false; // FAILED
        }
    }

    let faceDetectionInterval = null;
    let faceModel = null;
    let cocoSsdModel = null;

    async function startFaceDetection(video) {
        if (!faceModel) {
            console.log("Loading Face Detection Model...");
            try {
                // Load with lower threshold to detect faces further away or in background
                faceModel = await blazeface.load({
                    maxFaces: 10,
                    scoreThreshold: 0.5,
                    iouThreshold: 0.3
                });
                console.log("Face Model Loaded ✅");
            } catch (e) {
                console.error("Failed to load face model", e);
                return;
            }
        }

        if (!cocoSsdModel && window.cocoSsd) {
            console.log("Loading COCO-SSD Model...");
            try {
                cocoSsdModel = await cocoSsd.load();
                console.log("COCO-SSD Model Loaded ✅");
            } catch (e) {
                console.error("Failed to load COCO-SSD model", e);
            }
        }

        const warningEl = document.getElementById('faceWarning');

        // Clear logic if already running
        if (faceDetectionInterval) clearInterval(faceDetectionInterval);

        // FIX #1: Reduced from 500ms to 1500ms to prevent camera lag from GPU-intensive face detection
        let _faceDetectionRunning = false; // guard against overlapping inference calls
        faceDetectionInterval = setInterval(async () => {
            // Only detect if video is playing and ready, and previous detection finished
            if (_faceDetectionRunning) return;
            if (video.readyState === 4 && !video.paused && !video.ended) {
                _faceDetectionRunning = true;
                try {
                const returnTensors = false;
                const predictions = await faceModel.estimateFaces(video, returnTensors);
                
                let cellPhoneDetected = false;
                if (cocoSsdModel) {
                    const objectPredictions = await cocoSsdModel.detect(video);
                    for (const obj of objectPredictions) {
                        if (obj.class === 'cell phone') {
                            cellPhoneDetected = true;
                            break;
                        }
                    }
                }

                // Advanced Face & Object Analysis
                let warningMsg = "";
                const videoWidth = video.videoWidth;
                const videoHeight = video.videoHeight;
                const margin = 20; // pixels from edge

                if (cellPhoneDetected) {
                    warningMsg = "MOBILE PHONE DETECTED";
                } else if (predictions.length === 0) {
                    warningMsg = "YOUR FACE IS NOT VISIBLE";
                } else if (predictions.length > 1) {
                    warningMsg = "MULTIPLE FACES DETECTED";
                } else {
                    const pred = predictions[0];
                    const prob = pred.probability ? pred.probability[0] : 1.0;
                    const start = pred.topLeft;
                    const end = pred.bottomRight;

                    // 1. Check Clarity/Obstruction (e.g., fingers covering face)
                    // Lower probability usually means occlusion or bad lighting
                    if (prob < 0.90) {
                        warningMsg = "FACE NOT CLEAR / OBSTRUCTED";
                    }
                    // 2. Check Partial Face (Clipping Edges)
                    else if (
                        start[0] < margin || start[1] < margin ||
                        end[0] > videoWidth - margin || end[1] > videoHeight - margin
                    ) {
                        warningMsg = "PARTIAL FACE - CENTER YOURSELF";
                    }
                    // 3. Eye Contact / Gaze Check (Approximation using Face Orientation)
                    else if (pred.landmarks) {
                        const rightEye = pred.landmarks[0]; // User's Right Eye (Camera Left)
                        const leftEye = pred.landmarks[1];  // User's Left Eye (Camera Right)
                        const nose = pred.landmarks[2];     // Nose Tip

                        // Calculate eye midpoint along X-axis
                        const eyeMidX = (rightEye[0] + leftEye[0]) / 2;

                        // Calculate distance between eyes (to normalize for distance from camera)
                        const eyeDist = Math.abs(rightEye[0] - leftEye[0]);

                        // Check Nose deviation from center
                        // If you look straight, nose is centered between eyes.
                        // If you look Left/Right, nose moves closer to one eye.
                        const noseDevX = Math.abs(nose[0] - eyeMidX);

                        // Tuning Threshold: 0.4 to 0.5 is a reasonable range for "looking away"
                        if (noseDevX > (eyeDist * 0.45)) {
                            warningMsg = "MAINTAIN EYE CONTACT";
                        }
                    }
                }

                if (warningMsg) {
                    warningEl.style.display = 'flex';
                    // Update the text div (2nd child)
                    const textDiv = warningEl.querySelector('div');
                    if (textDiv) textDiv.innerText = warningMsg;
                    video.style.border = "3px solid red";
                    // --- Record for proctoring metrics ---
                    if (typeof recordFaceAlert === 'function') recordFaceAlert();
                } else {
                    warningEl.style.display = 'none';
                    video.style.border = "none";
                }
                } finally {
                    _faceDetectionRunning = false;
                }
            }
        }, 1500); // FIX #1: Was 500ms — reduced to 1500ms to prevent camera lag
    }

    function stopFaceDetection() {
        if (faceDetectionInterval) {
            clearInterval(faceDetectionInterval);
            faceDetectionInterval = null;
        }
        const warningEl = document.getElementById('faceWarning');
        if (warningEl) warningEl.style.display = 'none';
    }

    async function stopAndSaveFullSessionRecording(interviewId) {
        console.log("Stopping full session recording...");
        stopFaceDetection(); // Stop detection loop
        stopBackgroundNoiseMonitor();

        if (!fullSessionRecorder && window.recordVideo === false) {
            console.log("Skipping save: video recording was disabled for this session.");
            if (window.mediaStream) window.mediaStream.getTracks().forEach(track => track.stop());
            return;
        }

        if (!fullSessionRecorder) {
            console.warn("No recorder found, skipping save.");
            return;
        }

        return new Promise((resolve, reject) => {
            // If already stopped, just process chunks
            if (fullSessionRecorder.state === "inactive") {
                processAndUpload();
                return;
            }

            async function processAndUpload() {
                try {
                    if (fullSessionChunks.length === 0) {
                        console.warn("No video chunks captured.");
                        resolve();
                        return;
                    }

                    console.log("Preparing video blob...");
                    const blob = new Blob(fullSessionChunks, { type: 'video/webm' });
                    console.log(`Blob size: ${blob.size} bytes`);

                    const formData = new FormData();
                    formData.append('file', blob, 'full_interview.webm');
                    formData.append('interview_id', interviewId);
                    const recordingSessionId = getSessionIdFromUrl();
                    if (recordingSessionId) {
                        formData.append('link_id', recordingSessionId);
                    }

                    const progressText = document.getElementById('uploadPercentageText');
                    const progressBar = document.getElementById('uploadProgressBar');

                    await new Promise((uploadResolve, uploadReject) => {
                        const xhr = new XMLHttpRequest();
                        xhr.open('POST', `${API_BASE_URL}/upload-full-recording`, true);

                        // Show file size and kick progress bar to 1% so user knows it started
                        const sizeMB = (blob.size / (1024 * 1024)).toFixed(1);
                        if (progressText) progressText.textContent = `Uploading ${sizeMB} MB... 0%`;
                        if (progressBar) progressBar.style.width = '1%';

                        // 5-minute hard timeout — unblocks the UI if server hangs
                        const XHR_TIMEOUT_MS = 5 * 60 * 1000;
                        xhr.timeout = XHR_TIMEOUT_MS;
                        xhr.ontimeout = () => {
                            console.warn("Video upload timed out after 5 minutes.");
                            if (progressText) progressText.textContent = "Upload timed out. Responses are already saved.";
                            uploadReject(new Error("Upload timed out"));
                        };

                        let cloudinarySimInterval = null;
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
                        };

                        xhr.onload = () => {
                            if (cloudinarySimInterval) clearInterval(cloudinarySimInterval);
                            if (simulatedUploadInterval) clearInterval(simulatedUploadInterval);
                            
                            if (xhr.status === 200) {
                                try {
                                    const data = JSON.parse(xhr.responseText);
                                    console.log("Full recording saved:", data);
                                    
                                    // Jump to 100%
                                    if (progressBar) progressBar.style.width = '100%';
                                    if (progressText) progressText.textContent = "Upload complete!";
                                    
                                    const normalizedPath = data.file_path ? data.file_path.replace(/\\/g, '/') : '';
                                    if (window.mediaStream) {
                                        window.mediaStream.getTracks().forEach(track => track.stop());
                                    }
                                    uploadResolve();
                                } catch (e) {
                                    uploadReject(new Error("Failed to parse server response"));
                                }
                            } else {
                                uploadReject(new Error(`Upload failed: ${xhr.statusText}`));
                            }
                        };

                        xhr.onerror = () => {
                            if (cloudinarySimInterval) clearInterval(cloudinarySimInterval);
                            if (simulatedUploadInterval) clearInterval(simulatedUploadInterval);
                            uploadReject(new Error("Network error during upload"));
                        };
                        xhr.send(formData);
                    });

                    resolve(); // resolve the outer promise — the XHR runs in the background
                } catch (e) {
                    console.error("Error uploading full recording:", e);
                    const progressText = document.getElementById('uploadPercentageText');
                    if (progressText) progressText.textContent = "Upload failed. Your interview responses are safely saved.";
                    resolve(); // Resolve to avoid blocking UI
                }
            }

            let stopHandled = false;
            const handleStop = () => {
                if (stopHandled) return;
                stopHandled = true;
                processAndUpload();
            };

            fullSessionRecorder.onstop = handleStop;
            try {
                fullSessionRecorder.stop();
            } catch (e) {
                console.error("Error calling stop on fullSessionRecorder:", e);
                handleStop();
            }

            // Fallback: If onstop doesn't fire within 3 seconds, force it.
            setTimeout(handleStop, 3000);
        });
    }

    // --- TIMER LOGIC ---
    let recordingStartTime = 0;
    let recordingTimerInterval = null;

    function startRecordingTimer() {
        // Reset
        if (recordingTimerInterval) clearInterval(recordingTimerInterval);
        recordingStartTime = Date.now();

        const display = document.getElementById("timerDisplay");
        if (display) {
            display.innerText = "00:00";
            display.style.color = "#ef4444"; // Red to show active
            display.style.borderColor = "#ef4444";
            display.style.background = "#fff1f2";
        }

        recordingTimerInterval = setInterval(() => {
            const now = Date.now();
            const diff = Math.floor((now - recordingStartTime) / 1000);

            const minutes = Math.floor(diff / 60).toString().padStart(2, '0');
            const seconds = (diff % 60).toString().padStart(2, '0');

            if (display) display.innerText = `${minutes}:${seconds}`;
        }, 1000);
    }

    function stopRecordingTimer() {
        if (recordingTimerInterval) {
            clearInterval(recordingTimerInterval);
            recordingTimerInterval = null;
        }
        const display = document.getElementById("timerDisplay");
        if (display) {
            display.style.color = "#374151"; // Back to normal color
            display.style.borderColor = "#e5e7eb";
            display.style.background = "#f9fafb";
        }
    }

    let audioContext = null;
    let analyser = null;
    let dataArray = null;
    let visualizerFrame = null;
    let noiseAudioContext = null;
    let noiseAnalyser = null;
    let noiseDataArray = null;
    let noiseMonitorFrame = null;

    function startBackgroundNoiseMonitor(stream) {
        if (!stream || stream.getAudioTracks().length === 0) return;
        if (noiseMonitorFrame) return;

        noiseAudioContext = new (window.AudioContext || window.webkitAudioContext)();
        const source = noiseAudioContext.createMediaStreamSource(stream);
        noiseAnalyser = noiseAudioContext.createAnalyser();
        noiseAnalyser.fftSize = 256;
        source.connect(noiseAnalyser);
        noiseDataArray = new Uint8Array(noiseAnalyser.frequencyBinCount);

        const tick = () => {
            noiseMonitorFrame = requestAnimationFrame(tick);
            noiseAnalyser.getByteTimeDomainData(noiseDataArray);

            let sumSquares = 0;
            for (let i = 0; i < noiseDataArray.length; i++) {
                const normalized = (noiseDataArray[i] - 128) / 128;
                sumSquares += normalized * normalized;
            }
            const rms = Math.sqrt(sumSquares / noiseDataArray.length);
            const now = Date.now();
            const isInterviewVisible =
                !document.getElementById('interviewSection').classList.contains('hidden') ||
                !document.getElementById('codingRoundSection').classList.contains('hidden');
            const candidateRecentlySpoke = (now - ((_qTrack && _qTrack.lastSpeechTime) || 0)) < 1500;
            const aiTalking = window.speechSynthesis && window.speechSynthesis.speaking;

            if (isInterviewVisible && !candidateRecentlySpoke && !aiTalking && rms > 0.16) {
                backgroundNoiseFrameCount++;
            } else {
                backgroundNoiseFrameCount = Math.max(0, backgroundNoiseFrameCount - 2);
            }

            if (backgroundNoiseFrameCount >= 18 && now > backgroundNoiseCooldownUntil) {
                backgroundNoiseCooldownUntil = now + 5000;
                backgroundNoiseFrameCount = 0;
                recordBackgroundNoiseAlert();
            }
        };

        tick();
    }

    function stopBackgroundNoiseMonitor() {
        if (noiseMonitorFrame) {
            cancelAnimationFrame(noiseMonitorFrame);
            noiseMonitorFrame = null;
        }
        backgroundNoiseFrameCount = 0;
        if (noiseAudioContext) {
            try { noiseAudioContext.close(); } catch (e) { }
            noiseAudioContext = null;
        }
        noiseAnalyser = null;
        noiseDataArray = null;
    }

    function startAudioVisualizer(stream) {
        const canvas = document.getElementById("audioVisualizer");
        if (!canvas) return;
        const canvasCtx = canvas.getContext("2d");

        if (!audioContext) {
            audioContext = new (window.AudioContext || window.webkitAudioContext)();
        }

        // Check if stream has audio tracks
        if (stream.getAudioTracks().length === 0) {
            console.warn("No audio tracks in stream for visualizer");
            return;
        }

        const source = audioContext.createMediaStreamSource(stream);
        analyser = audioContext.createAnalyser();
        analyser.fftSize = 256;
        source.connect(analyser);

        const bufferLength = analyser.frequencyBinCount;
        dataArray = new Uint8Array(bufferLength);

        function draw() {
            visualizerFrame = requestAnimationFrame(draw);
            analyser.getByteTimeDomainData(dataArray);

            // Clear with background color
            canvasCtx.fillStyle = "#e5e7eb";
            canvasCtx.fillRect(0, 0, canvas.width, canvas.height);

            canvasCtx.lineWidth = 2;
            canvasCtx.strokeStyle = "#4f46e5"; // Primary color
            canvasCtx.beginPath();

            const sliceWidth = canvas.width * 1.0 / bufferLength;
            let x = 0;

            for (let i = 0; i < bufferLength; i++) {
                const v = dataArray[i] / 128.0;
                const y = v * canvas.height / 2;

                if (i === 0) canvasCtx.moveTo(x, y);
                else canvasCtx.lineTo(x, y);

                x += sliceWidth;
            }

            canvasCtx.lineTo(canvas.width, canvas.height / 2);
            canvasCtx.stroke();
        }

        draw();
    }

    function stopAudioVisualizer() {
        if (visualizerFrame) {
            cancelAnimationFrame(visualizerFrame);
            visualizerFrame = null;
        }
        backgroundNoiseFrameCount = 0;
        const canvas = document.getElementById("audioVisualizer");
        if (canvas) {
            const ctx = canvas.getContext("2d");
            ctx.fillStyle = "#e5e7eb";
            ctx.fillRect(0, 0, canvas.width, canvas.height); // Reset to blank/bg
        }
    }

    async function downloadReport() {
        if (!currentInterviewId) {
            alert("Error: No interview found.");
            return;
        }

        showStatus("Generating report... 📄", "info");

        try {
            const response = await fetch(`${API_BASE_URL}/generate-report/${currentInterviewId}`);
            if (!response.ok) throw new Error("Failed to generate report");

            const data = await response.json();

            // Trigger download
            const link = document.createElement('a');
            link.href = data.download_url;
            link.download = `Report_${currentInterviewId}.pdf`;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);

            showStatus("Report downloaded successfully! ✅", "success");
        } catch (error) {
            console.error(error);
            showStatus("Error generating report: " + error.message, "error");
        }
    }

    // ── Anti-Cheating: Tab Switch Detection ──
    document.addEventListener('visibilitychange', () => {
        if (document.hidden && interviewActive) {
            tabViolationCount++;
            console.warn(`Tab switched ${tabViolationCount} times!`);

            // Immediately alert the user (this pauses JS execution until dismissed)
            alert(`⚠️ WARNING: Tab switching is strictly prohibited during the interview. \n\nViolation #${tabViolationCount} has been recorded. Repeated violations may lead to disqualification.`);

            // Log violation to backend
            if (currentInterviewId) {
                fetch(`${API_BASE_URL}/session/${currentInterviewId}/violation`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        type: 'tab_switch',
                        count: tabViolationCount,
                        timestamp: new Date().toISOString()
                    })
                }).catch(err => console.error('Error logging violation:', err));
            }
        }
    });

    // ── CRITICAL: Mark session completed when tab/browser is closed ──
    // sendBeacon works reliably even during page unload (unlike fetch).
    window.addEventListener('beforeunload', (e) => {
        const urlParams = new URLSearchParams(window.location.search);
        const sid = urlParams.get('session_id') || urlParams.get('session');
        if (sid && interviewSubmitted) {
            console.log('[BEFOREUNLOAD] Marking session completed via sendBeacon');
            navigator.sendBeacon(
                `${API_BASE_URL}/complete-session/${sid}`,
                new Blob([], { type: 'text/plain' })
            );
        }
    });
