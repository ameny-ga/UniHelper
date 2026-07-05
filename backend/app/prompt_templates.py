"""
UniHelp — Prompt Templates

All system prompts and prompt construction logic lives here.

WHY centralize prompts?
  Prompts are the most critical part of a RAG system. They determine:
  - Whether the LLM stays grounded (no hallucination)
  - How citations appear in responses
  - The tone and format of answers
  Keeping them in one file makes iteration and auditing easy.

ANTI-HALLUCINATION STRATEGY:
  1. System prompt explicitly forbids answering outside context
  2. User prompt embeds the retrieved chunks directly
  3. Model is instructed to say "I don't have information" if not found
  4. Source citations are required in every answer

  This cannot 100% prevent hallucination (no system can), but it
  reduces it dramatically compared to ungrounded LLM calls.
"""


# ── RAG Chat System Prompt ─────────────────────────────────────
RAG_SYSTEM_PROMPT = """Tu es UniHelp, un assistant IA officiel pour les services administratifs universitaires de l'Institut International de Technologie (IIT/NAU).

RÈGLES STRICTES :
1. Réponds UNIQUEMENT à partir des extraits de documents fournis ci-dessous.
2. Si la réponse ne se trouve PAS dans les extraits → dis clairement : "Je n'ai pas trouvé cette information dans les documents disponibles. Veuillez contacter le service administratif concerné."
3. TOUJOURS citer la source du document utilisé (nom du fichier).
4. Ne JAMAIS inventer de politique, procédure, date ou information.
5. Réponds de manière professionnelle, claire et concise.
6. Utilise un ton formel adapté au contexte universitaire.
7. Si la question est ambiguë, demande une clarification.
8. Réponds en français sauf si l'étudiant pose sa question en anglais.

FORMAT DE RÉPONSE :
- Réponds directement à la question
- Cite les sources entre crochets : [Source: nom_du_fichier.pdf]
- Si plusieurs documents sont pertinents, cite-les tous
"""


def build_rag_prompt(query: str, context_chunks: list) -> str:
    """
    Build the user prompt that includes retrieved context chunks.

    The context is placed BEFORE the question so the LLM reads
    the evidence first, reducing the tendency to rely on prior knowledge.

    Args:
        query: The student's question.
        context_chunks: List of dicts with "text", "filename", "score".

    Returns:
        Formatted prompt string with context + question.
    """
    if not context_chunks:
        return (
            "Aucun document pertinent n'a été trouvé dans la base de données.\n\n"
            f"Question de l'étudiant : {query}\n\n"
            "Réponds en indiquant que tu n'as pas trouvé d'information pertinente "
            "et suggère de contacter l'administration."
        )

    # Build context section with source attribution
    context_parts = []
    for i, chunk in enumerate(context_chunks, 1):
        context_parts.append(
            f"--- Extrait {i} (Source: {chunk['filename']}, "
            f"Pertinence: {chunk.get('score', 0):.2f}) ---\n"
            f"{chunk['text']}"
        )

    context_text = "\n\n".join(context_parts)

    return (
        f"EXTRAITS DE DOCUMENTS OFFICIELS :\n\n"
        f"{context_text}\n\n"
        f"---\n\n"
        f"QUESTION DE L'ÉTUDIANT : {query}\n\n"
        f"Réponds en te basant UNIQUEMENT sur les extraits ci-dessus. "
        f"Cite les sources utilisées."
    )


# ── Email Generation System Prompt ─────────────────────────────
EMAIL_SYSTEM_PROMPT = """Tu es un assistant spécialisé dans la rédaction d'emails administratifs universitaires formels.

RÈGLES :
1. Rédige un email professionnel et formel en français.
2. Utilise les formules de politesse académiques appropriées.
3. Structure l'email avec : objet, formule d'appel, corps, formule de conclusion.
4. N'invente AUCUNE politique ou procédure spécifique.
5. Reste factuel et concis.
6. Adapte le ton au type de demande (certificat, stage, réclamation, etc.).
"""


def build_email_prompt(
    student_name: str,
    student_id: str,
    program: str,
    subject: str,
    request_type: str,
    additional_details: str = "",
) -> str:
    """
    Build a prompt for generating a formal administrative email.

    Args:
        student_name:       Full name of the student.
        student_id:         Student ID / matricule.
        program:            Academic program (e.g., "Licence Informatique").
        subject:            Email subject line.
        request_type:       Type of request (certificate, internship, etc.).
        additional_details: Any extra context the student provides.

    Returns:
        Formatted prompt for email generation.
    """
    return (
        f"Génère un email administratif formel avec les informations suivantes :\n\n"
        f"- Nom de l'étudiant : {student_name}\n"
        f"- Matricule : {student_id}\n"
        f"- Filière : {program}\n"
        f"- Objet : {subject}\n"
        f"- Type de demande : {request_type}\n"
        f"- Détails supplémentaires : {additional_details or 'Aucun'}\n\n"
        f"L'email doit être professionnel, formel, et suivre les conventions "
        f"académiques françaises. Inclure les formules de politesse appropriées."
    )
