import requests
from django.conf import settings

def send_telegram_notification(message):
    """
    Envía una notificación al administrador mediante un Bot de Telegram.
    """
    token = settings.TELEGRAM_BOT_TOKEN
    chat_id = settings.TELEGRAM_CHAT_ID
    
    if token == 'TU_BOT_TOKEN_AQUI' or not token:
        return # No configurado aún
        
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        'chat_id': chat_id,
        'text': message,
        'parse_mode': 'HTML'
    }
    
    try:
        requests.post(url, data=payload, timeout=10)
    except Exception as e:
        print(f"Error enviando notificación a Telegram: {e}")
