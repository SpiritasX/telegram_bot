from datetime import datetime

def format_datetime(dt_str: str) -> str:
    """Formats ISO datetime string to a human-readable format for the bot."""
    if not dt_str:
        return "N/A"
    # Basic slice and replace for now as used in TopicHandlers
    # 2023-10-27T14:44:00.000 -> 2023-10-27 14:44
    try:
        return dt_str[:16].replace('T', ' ')
    except Exception:
        return dt_str

def format_topic_info(details: dict) -> str:
    """Formats topic details into an HTML message."""
    message = f"<b>Naslov:</b> {details['title']}\n"
    message += f"<b>Opis:</b> {details['description'] or 'Nema opisa.'}\n\n"
    message += f"<b>Kreirano:</b> {format_datetime(details['created_at'])}\n"
    message += f"<b>Ažurirano:</b> {format_datetime(details['last_updated_at'])}\n"
    message += f"<b>Broj glasova:</b> {len(details['voters'])}\n"
    
    if details['sources']:
        message += "\n<b>Izvori:</b>\n"
        for s in details['sources']:
            if s['type'] == 'url':
                message += f"🔗 <a href='{s['content']}'>{s['name'] or 'Link'}</a>\n"
            else:
                message += f"📄 {s['name'] or 'Prilog'} (kliknite na dugme ispod za preuzimanje)\n"
    return message
