/**
 * UniHelp — Chat Page
 * 
 * The main Q&A interface where students ask questions.
 * Features:
 *   - Conversation history (in-memory)
 *   - Source citation display per answer
 *   - Loading state with animated dots
 *   - Suggestion chips for common questions
 *   - Error handling with user-friendly messages
 */

import { useState, useRef, useEffect } from 'react'
import { sendChatMessage } from '../services/api.js'

// Common questions students might ask — shown as suggestion chips
const SUGGESTIONS = [
    "Comment obtenir un certificat de scolarité ?",
    "Quelles sont les procédures d'inscription ?",
    "Comment justifier une absence ?",
    "Quelles bourses sont disponibles ?",
    "Comment valider un stage ?",
    "Quel est le calendrier académique ?",
]

export default function ChatPage() {
    const [messages, setMessages] = useState([])
    const [input, setInput] = useState('')
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState(null)
    const messagesEndRef = useRef(null)

    // Auto-scroll to bottom when new messages arrive
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }, [messages])

    /**
     * Send a message to the RAG pipeline and display the response.
     * @param {string} query - the question to ask
     */
    const handleSend = async (query = null) => {
        const text = query || input.trim()
        if (!text || loading) return

        // Add user message to conversation
        setMessages(prev => [...prev, { role: 'user', content: text }])
        setInput('')
        setLoading(true)
        setError(null)

        try {
            const response = await sendChatMessage(text)
            setMessages(prev => [
                ...prev,
                {
                    role: 'assistant',
                    content: response.answer,
                    sources: response.sources,
                },
            ])
        } catch (err) {
            setError(err.message)
            setMessages(prev => [
                ...prev,
                {
                    role: 'assistant',
                    content: `❌ Erreur : ${err.message}`,
                    isError: true,
                },
            ])
        } finally {
            setLoading(false)
        }
    }

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            handleSend()
        }
    }

    return (
        <div className="chat-container">
            {/* ── Messages Area ── */}
            <div className="chat-messages">
                {messages.length === 0 ? (
                    <div className="chat-welcome">
                        <span className="welcome-icon">🎓</span>
                        <h3>Bienvenue sur UniHelp</h3>
                        <p>
                            Je suis votre assistant IA pour les services administratifs
                            universitaires. Posez-moi une question sur les procédures,
                            règlements, inscriptions, ou tout autre sujet administratif.
                        </p>
                        <div className="chat-suggestions">
                            {SUGGESTIONS.map((s, i) => (
                                <button
                                    key={i}
                                    className="suggestion-chip"
                                    onClick={() => handleSend(s)}
                                >
                                    {s}
                                </button>
                            ))}
                        </div>
                    </div>
                ) : (
                    messages.map((msg, idx) => (
                        <div key={idx} className={`message ${msg.role}`}>
                            <div className="message-avatar">
                                {msg.role === 'assistant' ? '🤖' : '👤'}
                            </div>
                            <div className="message-content">
                                {/* Render message text as paragraphs */}
                                {msg.content.split('\n').map((line, i) => (
                                    line.trim() ? <p key={i}>{line}</p> : null
                                ))}

                                {/* Source citations */}
                                {msg.sources && msg.sources.length > 0 && (
                                    <div className="sources-section">
                                        <div className="sources-title">📚 Sources utilisées</div>
                                        {msg.sources.map((src, i) => (
                                            <span key={i} className="source-chip" title={src.text_preview}>
                                                📄 {src.filename}
                                                <span className="score">({(src.score * 100).toFixed(0)}%)</span>
                                            </span>
                                        ))}
                                    </div>
                                )}
                            </div>
                        </div>
                    ))
                )}

                {/* Loading indicator */}
                {loading && (
                    <div className="message assistant">
                        <div className="message-avatar">🤖</div>
                        <div className="message-content">
                            <div className="loading-dots">
                                <span></span><span></span><span></span>
                            </div>
                        </div>
                    </div>
                )}

                <div ref={messagesEndRef} />
            </div>

            {/* ── Input Area ── */}
            <div className="chat-input-area">
                <div className="chat-input-wrapper">
                    <textarea
                        className="chat-input"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyDown={handleKeyDown}
                        placeholder="Posez votre question..."
                        rows={1}
                        disabled={loading}
                        id="chat-input"
                    />
                    <button
                        className="btn btn-primary btn-icon"
                        onClick={() => handleSend()}
                        disabled={loading || !input.trim()}
                        id="send-button"
                        title="Envoyer"
                    >
                        {loading ? <div className="spinner"></div> : '➤'}
                    </button>
                </div>
            </div>
        </div>
    )
}
