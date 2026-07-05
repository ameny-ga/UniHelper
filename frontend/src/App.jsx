/**
 * UniHelp — App Component
 * 
 * Root component with routing and sidebar navigation.
 * Uses React Router for SPA navigation between pages.
 */

import { BrowserRouter as Router, Routes, Route, NavLink, useLocation } from 'react-router-dom'
import { useState, useEffect } from 'react'
import ChatPage from './pages/ChatPage.jsx'
import DocumentsPage from './pages/DocumentsPage.jsx'
import EmailPage from './pages/EmailPage.jsx'
import { checkHealth } from './services/api.js'

function AppContent() {
    const [healthStatus, setHealthStatus] = useState(null)
    const location = useLocation()

    // Check backend health on mount
    useEffect(() => {
        checkHealth()
            .then(data => setHealthStatus(data))
            .catch(() => setHealthStatus({ status: 'offline' }))
    }, [])

    return (
        <div className="app-layout">
            {/* ── Sidebar Navigation ── */}
            <aside className="sidebar">
                <div className="sidebar-header">
                    <div className="sidebar-logo">
                        <div className="logo-icon">🎓</div>
                        <div>
                            <h1>UniHelp</h1>
                            <span className="subtitle">Assistant IA Universitaire</span>
                        </div>
                    </div>
                </div>

                <nav className="sidebar-nav">
                    <NavLink
                        to="/"
                        className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
                        end
                    >
                        <span className="nav-icon">💬</span>
                        Chat Assistant
                    </NavLink>

                    <NavLink
                        to="/documents"
                        className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
                    >
                        <span className="nav-icon">📄</span>
                        Documents
                    </NavLink>

                    <NavLink
                        to="/email"
                        className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
                    >
                        <span className="nav-icon">✉️</span>
                        Générateur Email
                    </NavLink>
                </nav>

                <div className="sidebar-footer">
                    <div className="status-badge">
                        <div className={`status-dot ${healthStatus?.status === 'healthy' ? '' : 'offline'}`}></div>
                        <span>
                            {healthStatus?.status === 'healthy'
                                ? `API connectée · ${healthStatus.llm_model}`
                                : 'Backend hors ligne'}
                        </span>
                    </div>
                    {healthStatus && !healthStatus.api_key_configured && (
                        <div className="status-badge" style={{ marginTop: '4px', color: 'var(--accent-warning)' }}>
                            ⚠️ Clé API non configurée
                        </div>
                    )}
                </div>
            </aside>

            {/* ── Main Content Area ── */}
            <main className="main-content">
                <Routes>
                    <Route path="/" element={<ChatPage />} />
                    <Route path="/documents" element={<DocumentsPage />} />
                    <Route path="/email" element={<EmailPage />} />
                </Routes>
            </main>
        </div>
    )
}

export default function App() {
    return (
        <Router>
            <AppContent />
        </Router>
    )
}
