// ============================================
// CSPRO - Network Packet Analysis System
// Frontend Application Logic
// ============================================

class CSPROApp {
    constructor() {
        this.currentUser = null;
        this.currentView = 'dashboard';
        this.currentSession = null;
        this.captureSessionId = null;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.checkAuth();
    }

    setupEventListeners() {
        // Login
        document.getElementById('loginForm')?.addEventListener('submit', (e) => this.handleLogin(e));

        // Logout
        document.getElementById('logoutBtn')?.addEventListener('click', () => this.handleLogout());

        // Navigation
        document.querySelectorAll('.nav-item').forEach(item => {
            item.addEventListener('click', (e) => this.switchView(e.target.closest('.nav-item').dataset.view));
        });

        // Dashboard
        document.getElementById('uploadBtn')?.addEventListener('click', () => {
            document.getElementById('pcapFileInput').click();
        });
        document.getElementById('pcapFileInput')?.addEventListener('change', (e) => this.handleFileUpload(e));
        document.getElementById('refreshDashboard')?.addEventListener('click', () => this.loadDashboardStats());

        // Capture
        document.getElementById('startCaptureBtn')?.addEventListener('click', () => this.startCapture());
        document.getElementById('stopCaptureBtn')?.addEventListener('click', () => this.stopCapture());

        // Analysis
        document.getElementById('loadAnalysisBtn')?.addEventListener('click', () => this.loadAnalysis());
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => this.switchTab(e.target.dataset.tab));
        });

        // Sessions
        document.getElementById('refreshSessions')?.addEventListener('click', () => this.loadSessions());
    }

    async checkAuth() {
        try {
            const response = await fetch('/api/current-user', {
                credentials: 'include'
            });

            if (response.ok) {
                const data = await response.json();
                this.currentUser = data;
                this.showMainApp();
            }
        } catch (error) {
            console.log('Not authenticated');
        }
    }

    async handleLogin(e) {
        e.preventDefault();

        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        const errorDiv = document.getElementById('loginError');

        console.log('Login attempt:', username);

        try {
            const response = await fetch('/api/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ username, password }),
                credentials: 'include'
            });

            console.log('Response status:', response.status);
            const data = await response.json();
            console.log('Response data:', data);

            if (data.success) {
                console.log('Login successful, showing main app');
                this.currentUser = data;
                this.showMainApp();
            } else {
                console.error('Login failed:', data.error);
                errorDiv.textContent = data.error || 'Login failed';
                errorDiv.classList.add('show');
                setTimeout(() => errorDiv.classList.remove('show'), 3000);
            }
        } catch (error) {
            console.error('Login error:', error);
            errorDiv.textContent = 'Connection error. Please try again.';
            errorDiv.classList.add('show');
        }
    }

    async handleLogout() {
        try {
            await fetch('/api/logout', {
                method: 'POST',
                credentials: 'include'
            });

            this.currentUser = null;
            document.getElementById('mainApp').style.display = 'none';
            document.getElementById('loginScreen').style.display = 'flex';
        } catch (error) {
            console.error('Logout error:', error);
        }
    }

    showMainApp() {
        document.getElementById('loginScreen').style.display = 'none';
        document.getElementById('mainApp').style.display = 'flex';

        // Update user info
        document.getElementById('userName').textContent = this.currentUser.username;
        document.getElementById('userRole').textContent = this.currentUser.role;

        // Hide capture tab for non-admin users
        if (this.currentUser.role !== 'admin') {
            document.getElementById('captureNav').style.display = 'none';
        }

        // Load initial data
        this.loadDashboardStats();
        this.loadSessions();
        this.loadInterfaces();
    }

    switchView(viewName) {
        // Update navigation
        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.remove('active');
        });
        event.target.closest('.nav-item').classList.add('active');

        // Update views
        document.querySelectorAll('.view').forEach(view => {
            view.classList.remove('active');
        });
        document.getElementById(`${viewName}View`).classList.add('active');

        this.currentView = viewName;

        // Load view-specific data
        if (viewName === 'sessions') {
            this.loadSessions();
        }
    }

    async loadDashboardStats() {
        try {
            const response = await fetch('/api/dashboard/stats', {
                credentials: 'include'
            });
            const data = await response.json();

            document.getElementById('totalPackets').textContent = data.total_packets.toLocaleString();
            document.getElementById('totalSessions').textContent = data.total_sessions;
            document.getElementById('activeCaptures').textContent = data.active_captures;
            document.getElementById('protocolCount').textContent = Object.keys(data.protocol_distribution).length;

            this.renderProtocolChart(data.protocol_distribution);

        } catch (error) {
            console.error('Failed to load dashboard stats:', error);
        }
    }

    renderProtocolChart(protocols) {
        const canvas = document.getElementById('protocolChart');
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const width = canvas.width = canvas.offsetWidth;
        const height = canvas.height = 300;

        const colors = [
            '#6366f1', '#8b5cf6', '#ec4899', '#f59e0b',
            '#10b981', '#3b82f6', '#ef4444', '#14b8a6'
        ];

        const total = Object.values(protocols).reduce((a, b) => a + b, 0);
        let currentAngle = -Math.PI / 2;

        Object.entries(protocols).forEach(([protocol, count], index) => {
            const sliceAngle = (count / total) * 2 * Math.PI;

            ctx.beginPath();
            ctx.arc(width / 2, height / 2, Math.min(width, height) / 2 - 20, currentAngle, currentAngle + sliceAngle);
            ctx.lineTo(width / 2, height / 2);
            ctx.fillStyle = colors[index % colors.length];
            ctx.fill();

            currentAngle += sliceAngle;
        });

        // Legend
        let legendY = 20;
        Object.entries(protocols).forEach(([protocol, count], index) => {
            ctx.fillStyle = colors[index % colors.length];
            ctx.fillRect(10, legendY, 15, 15);
            ctx.fillStyle = '#f1f5f9';
            ctx.font = '12px Inter';
            ctx.fillText(`${protocol}: ${count}`, 30, legendY + 12);
            legendY += 25;
        });
    }

    async handleFileUpload(e) {
        const file = e.target.files[0];
        if (!file) return;

        const formData = new FormData();
        formData.append('file', file);

        const progressDiv = document.getElementById('uploadProgress');
        progressDiv.style.display = 'block';

        try {
            const response = await fetch('/api/upload-pcap', {
                method: 'POST',
                body: formData,
                credentials: 'include'
            });

            const contentType = response.headers.get("content-type");
            let data;
            if (contentType && contentType.indexOf("application/json") !== -1) {
                data = await response.json();
            } else {
                const text = await response.text();
                console.error("Non-JSON response:", text);
                throw new Error("Server returned an invalid response (not JSON). Check console for details.");
            }

            if (data.success) {
                this.showNotification('✅ File uploaded and analyzed successfully!', 'success');
                this.loadDashboardStats();
                this.loadSessions();

                // Populate session selector
                await this.populateSessionSelector();

                // Auto-switch to analysis view
                setTimeout(() => {
                    this.switchView('analysis');
                    document.getElementById('sessionSelect').value = data.session_id;
                    this.loadAnalysis();
                }, 1000);
            } else {
                this.showNotification('❌ ' + data.error, 'error');
            }
        } catch (error) {
            this.showNotification('❌ Upload failed: ' + error.message, 'error');
        } finally {
            progressDiv.style.display = 'none';
            e.target.value = '';
        }
    }

    async loadInterfaces() {
        if (this.currentUser?.role !== 'admin') return;

        try {
            const response = await fetch('/api/capture/interfaces', {
                credentials: 'include'
            });
            const interfaces = await response.json();

            const select = document.getElementById('interfaceSelect');
            select.innerHTML = '<option value="">Select an interface...</option>';

            interfaces.forEach(iface => {
                const option = document.createElement('option');
                option.value = iface.name;
                option.textContent = `${iface.name} (${iface.address})`;
                select.appendChild(option);
            });
        } catch (error) {
            console.error('Failed to load interfaces:', error);
        }
    }

    async startCapture() {
        const selectedInterface = document.getElementById('interfaceSelect').value;
        const packetCount = parseInt(document.getElementById('packetCount').value);

        if (!selectedInterface) {
            this.showNotification('⚠️ Please select a network interface', 'warning');
            return;
        }

        try {
            const response = await fetch('/api/capture/start', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ interface: selectedInterface, packet_count: packetCount }),
                credentials: 'include'
            });

            const data = await response.json();

            if (data.success) {
                this.captureSessionId = data.session_id;
                this.showNotification('✅ Capture started on ' + selectedInterface, 'success');

                // Update UI
                document.getElementById('startCaptureBtn').style.display = 'none';
                document.getElementById('stopCaptureBtn').style.display = 'flex';
                document.getElementById('captureInfo').style.display = 'grid';
                document.getElementById('captureSessionId').textContent = data.session_id;
                document.getElementById('captureInterface').textContent = selectedInterface;

                const statusDiv = document.getElementById('captureStatus');
                statusDiv.innerHTML = '<span class="status-dot" style="background: #ef4444;"></span><span>Capturing...</span>';

                // Poll for status
                this.pollCaptureStatus();
            } else {
                this.showNotification('❌ ' + data.error, 'error');
            }
        } catch (error) {
            this.showNotification('❌ Failed to start capture: ' + error.message, 'error');
        }
    }

    async stopCapture() {
        if (!this.captureSessionId) return;

        try {
            const response = await fetch(`/api/capture/stop/${this.captureSessionId}`, {
                method: 'POST',
                credentials: 'include'
            });

            const data = await response.json();

            if (data.success) {
                this.showNotification('✅ Capture stopped', 'success');

                // Update UI
                document.getElementById('startCaptureBtn').style.display = 'flex';
                document.getElementById('stopCaptureBtn').style.display = 'none';

                const statusDiv = document.getElementById('captureStatus');
                statusDiv.innerHTML = '<span class="status-dot"></span><span>Ready</span>';

                // Refresh data
                this.loadDashboardStats();
                this.loadSessions();

                this.captureSessionId = null;
            } else {
                this.showNotification('❌ ' + data.error, 'error');
            }
        } catch (error) {
            this.showNotification('❌ Failed to stop capture: ' + error.message, 'error');
        }
    }

    async pollCaptureStatus() {
        if (!this.captureSessionId) return;

        try {
            const response = await fetch(`/api/capture/status/${this.captureSessionId}`, {
                credentials: 'include'
            });
            const data = await response.json();

            document.getElementById('capturedPackets').textContent = data.packet_count;

            if (data.status === 'running') {
                setTimeout(() => this.pollCaptureStatus(), 1000);
            }
        } catch (error) {
            console.error('Failed to poll capture status:', error);
        }
    }

    async populateSessionSelector() {
        try {
            const response = await fetch('/api/sessions', {
                credentials: 'include'
            });
            const sessions = await response.json();

            const select = document.getElementById('sessionSelect');
            select.innerHTML = '<option value="">Select a session...</option>';

            sessions.forEach(session => {
                const option = document.createElement('option');
                option.value = session.session_id;
                option.textContent = `${session.filename} (${session.packet_count} packets)`;
                select.appendChild(option);
            });
        } catch (error) {
            console.error('Failed to load sessions:', error);
        }
    }

    async loadAnalysis() {
        const sessionId = document.getElementById('sessionSelect').value;

        if (!sessionId) {
            this.showNotification('⚠️ Please select a session', 'warning');
            return;
        }

        try {
            const response = await fetch(`/api/analysis/${sessionId}`, {
                credentials: 'include'
            });
            const data = await response.json();

            // Show results
            document.getElementById('analysisContent').style.display = 'none';
            document.getElementById('analysisResults').style.display = 'block';

            // Render overview
            this.renderOverview(data);

            // Render packets
            this.renderPackets(data.packet_details);

            // Render conversations
            this.renderConversations(data.conversations);

            // Render statistics
            this.renderStatistics(data.statistics);

        } catch (error) {
            this.showNotification('❌ Failed to load analysis: ' + error.message, 'error');
        }
    }

    renderOverview(data) {
        const summary = data.summary;
        const summaryHTML = `
            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 1rem;">
                <div>
                    <strong>Total Packets:</strong> ${summary.total_packets.toLocaleString()}
                </div>
                <div>
                    <strong>Total Bytes:</strong> ${this.formatBytes(summary.total_bytes)}
                </div>
                <div>
                    <strong>Duration:</strong> ${summary.duration.toFixed(2)}s
                </div>
                <div>
                    <strong>Avg Packet Size:</strong> ${summary.avg_packet_size.toFixed(2)} bytes
                </div>
            </div>
        `;
        document.getElementById('summaryContent').innerHTML = summaryHTML;

        const protocolHTML = Object.entries(data.protocols)
            .map(([proto, count]) => `
                <div style="display: flex; justify-content: space-between; padding: 0.5rem; background: var(--bg-secondary); border-radius: 6px; margin-bottom: 0.5rem;">
                    <span>${proto}</span>
                    <strong style="color: var(--primary-light);">${count}</strong>
                </div>
            `).join('');
        document.getElementById('protocolBreakdown').innerHTML = protocolHTML;
    }

    renderPackets(packets) {
        const tbody = document.getElementById('packetTableBody');
        tbody.innerHTML = packets.map((pkt, idx) => `
            <tr onclick="app.showPacketDetails(${idx})">
                <td>${pkt.number}</td>
                <td>${new Date(pkt.time * 1000).toLocaleTimeString()}</td>
                <td>${pkt.src || '-'}</td>
                <td>${pkt.dst || '-'}</td>
                <td>${pkt.protocol}</td>
                <td>${pkt.length}</td>
                <td>${pkt.info}</td>
            </tr>
        `).join('');

        this.currentPackets = packets;
    }

    showPacketDetails(index) {
        const packet = this.currentPackets[index];
        const detailsDiv = document.getElementById('packetDetails');

        const infoHTML = `
            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 1rem; margin-bottom: 1rem;">
                <div><strong>Packet #:</strong> ${packet.number}</div>
                <div><strong>Protocol:</strong> ${packet.protocol}</div>
                <div><strong>Source:</strong> ${packet.src || '-'}</div>
                <div><strong>Destination:</strong> ${packet.dst || '-'}</div>
                <div><strong>Length:</strong> ${packet.length} bytes</div>
                <div><strong>Time:</strong> ${new Date(packet.time * 1000).toLocaleString()}</div>
            </div>
            <div style="padding: 0.75rem; background: var(--bg-secondary); border-radius: 6px;">
                <strong>Info:</strong> ${packet.info}
            </div>
        `;

        document.getElementById('packetInfo').innerHTML = infoHTML;
        document.getElementById('hexDump').textContent = packet.hex_dump || 'No hex dump available';

        detailsDiv.style.display = 'block';
        detailsDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    renderConversations(conversations) {
        const html = conversations.map(conv => `
            <div style="background: var(--bg-card); border: 1px solid var(--border-color); border-radius: var(--border-radius-sm); padding: 1rem; margin-bottom: 1rem;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                    <strong>${conv.endpoints[0]} ↔ ${conv.endpoints[1]}</strong>
                    <span style="color: var(--text-muted);">${conv.protocols.join(', ')}</span>
                </div>
                <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 0.5rem; font-size: 0.9rem;">
                    <div>Packets: <strong style="color: var(--primary-light);">${conv.packets}</strong></div>
                    <div>Bytes: <strong style="color: var(--primary-light);">${this.formatBytes(conv.bytes)}</strong></div>
                </div>
            </div>
        `).join('');

        document.getElementById('conversationsContent').innerHTML = html || '<p>No conversations found</p>';
    }

    renderStatistics(stats) {
        const renderList = (items, label) => items.map(item => `
            <div style="display: flex; justify-content: space-between; padding: 0.5rem; background: var(--bg-secondary); border-radius: 6px; margin-bottom: 0.5rem;">
                <span>${item[label]}</span>
                <strong style="color: var(--primary-light);">${item.count}</strong>
            </div>
        `).join('');

        document.getElementById('topSources').innerHTML = renderList(stats.top_sources, 'ip');
        document.getElementById('topDestinations').innerHTML = renderList(stats.top_destinations, 'ip');
        document.getElementById('topPorts').innerHTML = renderList(stats.top_ports, 'port');
    }

    async loadSessions() {
        try {
            const response = await fetch('/api/sessions', {
                credentials: 'include'
            });
            const sessions = await response.json();

            const grid = document.getElementById('sessionsGrid');

            if (sessions.length === 0) {
                grid.innerHTML = `
                    <div class="empty-state">
                        <div class="empty-icon">📁</div>
                        <h3>No Sessions Available</h3>
                        <p>Upload a PCAP file or start a live capture to create a session</p>
                    </div>
                `;
                return;
            }

            grid.innerHTML = sessions.map(session => `
                <div class="session-card">
                    <div class="session-header" onclick="app.loadSessionAnalysis('${session.session_id}')">
                        <div class="session-icon">📊</div>
                        <div class="session-info">
                            <h4>${session.filename}</h4>
                            <div class="session-meta">${new Date(session.timestamp).toLocaleString()}</div>
                        </div>
                    </div>
                    <div class="session-stats">
                        <div class="session-stat">
                            <strong>${session.packet_count.toLocaleString()}</strong>
                            Packets
                        </div>
                        <div class="session-stat">
                            <strong>${session.session_id.substring(0, 8)}...</strong>
                            Session ID
                        </div>
                    </div>
                    <div class="session-actions" style="margin-top: 1rem; padding-top: 1rem; border-top: 1px solid var(--border-color); display: flex; gap: 0.5rem;">
                        <button onclick="event.stopPropagation(); app.loadSessionAnalysis('${session.session_id}')" class="btn-secondary" style="flex: 1; padding: 0.5rem;">
                            View
                        </button>
                        <button onclick="event.stopPropagation(); app.deleteSession('${session.session_id}', '${session.filename}')" class="btn-danger" style="flex: 1; padding: 0.5rem;">
                            Delete
                        </button>
                    </div>
                </div>
            `).join('');

            // Also populate session selector
            await this.populateSessionSelector();

        } catch (error) {
            console.error('Failed to load sessions:', error);
        }
    }

    loadSessionAnalysis(sessionId) {
        document.getElementById('sessionSelect').value = sessionId;
        this.switchView('analysis');
        this.loadAnalysis();
    }

    async deleteSession(sessionId, filename) {
        if (!confirm(`Are you sure you want to delete session: ${filename}?`)) {
            return;
        }

        try {
            const response = await fetch(`/api/sessions/${sessionId}`, {
                method: 'DELETE',
                credentials: 'include'
            });

            const data = await response.json();

            if (data.success) {
                this.showNotification('✅ Session deleted successfully', 'success');
                this.loadSessions();
                this.loadDashboardStats();
            } else {
                this.showNotification('❌ ' + data.error, 'error');
            }
        } catch (error) {
            this.showNotification('❌ Failed to delete session: ' + error.message, 'error');
        }
    }

    switchTab(tabName) {
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        event.target.classList.add('active');

        document.querySelectorAll('.tab-pane').forEach(pane => {
            pane.classList.remove('active');
        });
        document.getElementById(`${tabName}Tab`).classList.add('active');
    }

    formatBytes(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
    }

    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 1rem 1.5rem;
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: var(--border-radius-sm);
            box-shadow: var(--shadow-lg);
            z-index: 1000;
            animation: slideIn 0.3s;
            max-width: 400px;
        `;
        notification.textContent = message;

        document.body.appendChild(notification);

        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s';
            setTimeout(() => notification.remove(), 300);
        }, 3000);
    }
}

// Global functions
function closePacketDetails() {
    document.getElementById('packetDetails').style.display = 'none';
}

// Initialize app
const app = new CSPROApp();

// Add animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(400px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(400px); opacity: 0; }
    }
`;
document.head.appendChild(style);
