/**
 * UniHelp — Email Generator Page
 * 
 * Generates formal administrative emails using LLM.
 * Features:
 *   - Form with student info and request details
 *   - Pre-defined request types
 *   - Generated email preview
 *   - Copy to clipboard
 *   - Editable output before sending
 * 
 * IMPORTANT: Generated emails are drafts — students should
 * review and edit before sending to administration.
 */

import { useState, useEffect } from 'react'
import { generateEmail } from '../services/api.js'

// Pre-defined request types for the dropdown
const REQUEST_TYPES = [
    { value: 'Demande de certificat de scolarité', label: 'Certificat de scolarité' },
    { value: 'Demande de relevé de notes', label: 'Relevé de notes' },
    { value: 'Autorisation de stage', label: 'Autorisation de stage' },
    { value: 'Justification d\'absence', label: 'Justification d\'absence' },
    { value: 'Réclamation', label: 'Réclamation' },
    { value: 'Demande de rattrapage', label: 'Demande de rattrapage' },
    { value: 'Clarification de paiement', label: 'Clarification de paiement' },
    { value: 'Demande de bourse', label: 'Demande de bourse' },
    { value: 'Autre demande administrative', label: 'Autre demande' },
]

export default function EmailPage() {
    const [form, setForm] = useState({
        student_name: '',
        student_id: '',
        program: '',
        subject: '',
        request_type: REQUEST_TYPES[0].value,
        additional_details: '',
    })
    const [generatedEmail, setGeneratedEmail] = useState('')
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState(null)
    const [copied, setCopied] = useState(false)
    const [isEditing, setIsEditing] = useState(false)

    // Update form field
    function updateField(field, value) {
        setForm(prev => ({ ...prev, [field]: value }))
    }

    // Auto-generate subject based on request type
    useEffect(() => {
        const selectedType = REQUEST_TYPES.find(t => t.value === form.request_type)
        if (selectedType && !form.subject) {
            updateField('subject', form.request_type)
        }
    }, [form.request_type])

    /** Submit form and generate email via LLM */
    async function handleGenerate(e) {
        e.preventDefault()
        setLoading(true)
        setError(null)
        setGeneratedEmail('')
        setIsEditing(false)

        try {
            const result = await generateEmail(form)
            setGeneratedEmail(result.email)
        } catch (err) {
            setError(err.message)
        } finally {
            setLoading(false)
        }
    }

    /** Copy generated email to clipboard */
    async function handleCopy() {
        try {
            await navigator.clipboard.writeText(generatedEmail)
            setCopied(true)
            setTimeout(() => setCopied(false), 2000)
        } catch {
            // Fallback for older browsers
            const textarea = document.createElement('textarea')
            textarea.value = generatedEmail
            document.body.appendChild(textarea)
            textarea.select()
            document.execCommand('copy')
            document.body.removeChild(textarea)
            setCopied(true)
            setTimeout(() => setCopied(false), 2000)
        }
    }

    // Check if form is valid enough to submit
    const isFormValid = form.student_name.length >= 2
        && form.student_id.length >= 1
        && form.program.length >= 2
        && form.subject.length >= 5

    return (
        <>
            <div className="page-header">
                <h2>✉️ Générateur d'Email Administratif</h2>
                <p>Générez des emails formels pour vos demandes administratives.</p>
            </div>

            <div className="page-body">
                <div className="email-layout">
                    {/* ── Form Panel ── */}
                    <div>
                        <div className="card">
                            <div className="card-header">
                                <h3 className="card-title">Informations</h3>
                            </div>

                            <form onSubmit={handleGenerate}>
                                <div className="form-group">
                                    <label className="form-label" htmlFor="student-name">Nom complet *</label>
                                    <input
                                        id="student-name"
                                        className="form-input"
                                        type="text"
                                        value={form.student_name}
                                        onChange={(e) => updateField('student_name', e.target.value)}
                                        placeholder="Ex: Ahmed Ben Ali"
                                        required
                                    />
                                </div>

                                <div className="form-group">
                                    <label className="form-label" htmlFor="student-id">Matricule *</label>
                                    <input
                                        id="student-id"
                                        className="form-input"
                                        type="text"
                                        value={form.student_id}
                                        onChange={(e) => updateField('student_id', e.target.value)}
                                        placeholder="Ex: 2024/INF/0123"
                                        required
                                    />
                                </div>

                                <div className="form-group">
                                    <label className="form-label" htmlFor="program">Filière *</label>
                                    <input
                                        id="program"
                                        className="form-input"
                                        type="text"
                                        value={form.program}
                                        onChange={(e) => updateField('program', e.target.value)}
                                        placeholder="Ex: Licence Informatique — 3ème année"
                                        required
                                    />
                                </div>

                                <div className="form-group">
                                    <label className="form-label" htmlFor="request-type">Type de demande *</label>
                                    <select
                                        id="request-type"
                                        className="form-select"
                                        value={form.request_type}
                                        onChange={(e) => {
                                            updateField('request_type', e.target.value)
                                            updateField('subject', e.target.value)
                                        }}
                                    >
                                        {REQUEST_TYPES.map((t) => (
                                            <option key={t.value} value={t.value}>{t.label}</option>
                                        ))}
                                    </select>
                                </div>

                                <div className="form-group">
                                    <label className="form-label" htmlFor="subject">Objet de l'email *</label>
                                    <input
                                        id="subject"
                                        className="form-input"
                                        type="text"
                                        value={form.subject}
                                        onChange={(e) => updateField('subject', e.target.value)}
                                        placeholder="Objet de votre email"
                                        required
                                    />
                                </div>

                                <div className="form-group">
                                    <label className="form-label" htmlFor="details">Détails supplémentaires</label>
                                    <textarea
                                        id="details"
                                        className="form-textarea"
                                        value={form.additional_details}
                                        onChange={(e) => updateField('additional_details', e.target.value)}
                                        placeholder="Ajoutez des précisions si nécessaire..."
                                        rows={4}
                                    />
                                </div>

                                <button
                                    type="submit"
                                    className="btn btn-primary"
                                    disabled={loading || !isFormValid}
                                    id="generate-email-button"
                                    style={{ width: '100%' }}
                                >
                                    {loading ? '⏳ Génération en cours...' : '✨ Générer l\'email'}
                                </button>
                            </form>
                        </div>
                    </div>

                    {/* ── Output Panel ── */}
                    <div>
                        <div className="email-output">
                            <div className="email-output-header">
                                <h3>📨 Email Généré</h3>
                                <div style={{ display: 'flex', gap: '0.5rem' }}>
                                    {generatedEmail && (
                                        <>
                                            <button
                                                className="btn btn-secondary"
                                                onClick={() => setIsEditing(!isEditing)}
                                                style={{ fontSize: '0.75rem', padding: '0.25rem 0.75rem' }}
                                            >
                                                {isEditing ? '👁 Aperçu' : '✏️ Modifier'}
                                            </button>
                                            <button
                                                className="btn btn-secondary"
                                                onClick={handleCopy}
                                                style={{ fontSize: '0.75rem', padding: '0.25rem 0.75rem' }}
                                                id="copy-email-button"
                                            >
                                                {copied ? '✅ Copié !' : '📋 Copier'}
                                            </button>
                                        </>
                                    )}
                                </div>
                            </div>

                            <div className={`email-output-body ${generatedEmail ? 'has-content' : ''}`}>
                                {loading ? (
                                    <div style={{ textAlign: 'center', padding: '3rem' }}>
                                        <div className="loading-dots" style={{ justifyContent: 'center' }}>
                                            <span></span><span></span><span></span>
                                        </div>
                                        <p style={{ marginTop: '1rem', color: 'var(--text-muted)' }}>
                                            Génération de l'email...
                                        </p>
                                    </div>
                                ) : error ? (
                                    <div style={{ color: 'var(--accent-danger)' }}>
                                        ❌ Erreur : {error}
                                    </div>
                                ) : generatedEmail ? (
                                    isEditing ? (
                                        <textarea
                                            className="form-textarea"
                                            value={generatedEmail}
                                            onChange={(e) => setGeneratedEmail(e.target.value)}
                                            style={{
                                                width: '100%',
                                                minHeight: '400px',
                                                background: 'transparent',
                                                border: 'none',
                                                color: 'var(--text-primary)',
                                                resize: 'vertical',
                                                outline: 'none',
                                            }}
                                        />
                                    ) : (
                                        generatedEmail
                                    )
                                ) : (
                                    <div style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '3rem' }}>
                                        <p>Remplissez le formulaire et cliquez sur "Générer" pour créer votre email.</p>
                                        <p style={{ marginTop: '0.5rem', fontSize: '0.75rem' }}>
                                            ⚠️ Vérifiez et modifiez l'email avant envoi.
                                        </p>
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </>
    )
}
