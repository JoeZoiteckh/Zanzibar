import json
from celery import shared_task
from rest_framework.response import Response
from rest_framework import status
from rest_framework import serializers
from django.conf import settings
from openai import OpenAI
from django.db.models import Q
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

from core.logger import setup_logger
from core.models import DiningSection
from zam.settings import get_config

logger = setup_logger('sendgrid_email', 'logs/sendgrid_emails.log')

SENDGRID_API_KEY = get_config('SENDGRID_API_KEY')
DEFAULT_FROM_EMAIL = get_config('DEFAULT_FROM_EMAIL')
CLIENT_RECEIVER_EMAIL = get_config('CLIENT_RECEIVER_EMAIL')

TRANSLATED_LANGUAGES = ["en", "it", "pl", "de", "ru", "he", "es", "ar"]

def response(success, message, status_code=None, data=None):
    final_status = status_code if status_code else status.HTTP_200_OK if success else status.HTTP_400_BAD_REQUEST
    res = {
        'success':success,
        'message' if success else 'error':message,
        'status':final_status,
        'data':data or []
    }
    return Response(res, status=final_status)

def required_field(data, field, display):
    value = data.get(field, None)
    if value is None:
        raise serializers.ValidationError({field: f"{display} is required"})
    return value
        

def get_lang_code(request):
    lang_param:str = request.query_params.get('lang', 'en')

    valid_languages = { f"{lang[1]}({lang[0]})" for lang in settings.LANGUAGES}

    if lang_param.lower() not in TRANSLATED_LANGUAGES:
        raise serializers.ValidationError(f"Invalid language code. Supported languages: {', '.join(valid_languages)}")
    return lang_param

dining_time_content = {
    "BF": {
        "en": "Breakfast",
        "it": "Colazione",
        "pl": "Śniadanie",
        "de": "Frühstück",
        "ru": "Завтрак",
        "he": "ארוחת בוקר",
        "es": "Desayuno",
        "ar": "إفطار"
    },
    "L": {
        "en": "Lunch",
        "it": "Pranzo",
        "pl": "Obiad",
        "de": "Mittagessen",
        "ru": "Обед",
        "he": "ארוחת צהריים",
        "es": "Almuerzo",
        "ar": "غداء"
    },
    "D": {
        "en": "Dinner",
        "it": "Cena",
        "pl": "Kolacja",
        "de": "Abendessen",
        "ru": "Ужин",
        "he": "ארוחת ערב",
        "es": "Cena",
        "ar": "عشاء"
    },
    "TT": {
        "en": "Tea Time",
        "it": "Ora del tè",
        "pl": "Czas na herbatę",
        "de": "Teestunde",
        "ru": "Чайное время",
        "he": "זמן תה",
        "es": "Hora del té",
        "ar": "وقت الشاي"
    },
    "BAR": {
        "en": "Bar",
        "it": "Bar",
        "pl": "Bar",
        "de": "Bar",
        "ru": "Бар",
        "he": "בר",
        "es": "Bar",
        "ar": "بار"
    }
}

# Update only if the field is empty (None or empty dict)
DiningSection.objects.filter(Q(translated_menu_time__isnull=True) | Q(translated_menu_time={})).update(translated_menu_time=dining_time_content)

# @shared_task
def send_contact_us_email(name, email, phone, subject, message):
    logger.info("Contact email send initiated for %s", email)

    sg = SendGridAPIClient(SENDGRID_API_KEY)

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <body style="margin:0; padding:0; background:#f4f6f8; font-family:Arial, Helvetica, sans-serif;">

        <table width="100%" cellpadding="0" cellspacing="0" style="padding:30px 0; background:#f4f6f8;">
            <tr>
                <td align="center">

                    <table width="600" cellpadding="0" cellspacing="0"
                        style="background:#ffffff; border-radius:12px; overflow:hidden;">

                        <!-- Header -->
                        <tr>
                            <td style="background:#0f172a; padding:25px; text-align:center;">
                                <h2 style="margin:0; color:#ffffff;">
                                    New Contact Enquiry
                                </h2>
                                <p style="margin:8px 0 0; color:#cbd5e1; font-size:14px;">
                                    Website Contact Form Submission
                                </p>
                            </td>
                        </tr>

                        <!-- Body -->
                        <tr>
                            <td style="padding:30px;">

                                <p style="margin:0 0 20px; color:#111827;">
                                    A new enquiry has been submitted from the website.
                                </p>

                                <table width="100%" cellpadding="0" cellspacing="0">

                                    <tr>
                                        <td style="padding:12px 0; border-bottom:1px solid #e5e7eb;">
                                            <strong>Name:</strong><br>
                                            {name}
                                        </td>
                                    </tr>

                                    <tr>
                                        <td style="padding:12px 0; border-bottom:1px solid #e5e7eb;">
                                            <strong>Email:</strong><br>
                                            <a href="mailto:{email}" style="color:#2563eb;">
                                                {email}
                                            </a>
                                        </td>
                                    </tr>

                                    <tr>
                                        <td style="padding:12px 0; border-bottom:1px solid #e5e7eb;">
                                            <strong>Phone:</strong><br>
                                            {phone}
                                        </td>
                                    </tr>

                                    <tr>
                                        <td style="padding:12px 0;">
                                            <strong>Message:</strong><br>
                                            <div style="margin-top:8px; background:#f9fafb; padding:15px; border-radius:8px; line-height:1.6;">
                                                {message}
                                            </div>
                                        </td>
                                    </tr>

                                </table>

                            </td>
                        </tr>

                        <!-- Footer -->
                        <tr>
                            <td style="background:#f9fafb; padding:18px; text-align:center; font-size:13px; color:#6b7280;">
                                Auto-generated from website contact form
                            </td>
                        </tr>

                    </table>

                </td>
            </tr>
        </table>

    </body>
    </html>
    """

    mail = Mail(
        from_email=DEFAULT_FROM_EMAIL,
        to_emails=CLIENT_RECEIVER_EMAIL,
        subject=subject,
        html_content=html_content
    )

    mail.reply_to = email

    error = None

    try:
        response = sg.send(mail)

        logger.info(
            "Contact email sent successfully | user_email=%s | status_code=%s",
            email,
            response.status_code
        )

    except Exception as e:
        error = str(e)

        if hasattr(e, "response") and e.response is not None:
            error += f" | Response Body: {e.response.body}"

        logger.error(
            "Failed to send contact email | user_email=%s | error=%s",
            email,
            error
        )

    return error