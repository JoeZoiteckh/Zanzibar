import json
from django.conf import settings
from django.apps import apps
from openai import OpenAI
from celery import shared_task

from core.utils import TRANSLATED_LANGUAGES
from core.logger import setup_logger

@shared_task
def test_task():
    return "Celery is working!"

@shared_task
def translate_content(request, fields, model_name, object_id=None):
    print(f"Function Started")
    print(f"Model Name:{model_name}, ID: {object_id}")
    try:
        client = OpenAI(api_key=settings.GPT_API_KEY)
        
        # Create a dictionary of field values from request
        content_dict = {field[0]: request.get(field[0], '') if field[1] == 'str' else json.loads(request.get(field[0], {})) for field in fields}

        system_prompt = """
            You are an expert multilingual translator. You will receive a JSON object containing fields and their content in English.
            Translate each field's content into the following languages: English (en), Italian (it), Polish (pl), German (de), Russian (ru), Hebrew (he), Spanish (es), and Arabic (ar).
            Return a JSON object where each field contains nested translations for each language code.

            Expected output format:
            {
                "field1": {
                    "en": "English translation",
                    "it": "Italian translation",
                    "pl": "Polish translation",
                    ...
                },
                "field2": {
                    "en": "English translation",
                    "it": "Italian translation",
                    "pl": "Polish translation",
                    ...
                }
            }
            or 
            Some times data comes like this "key": ["value1, "value2"] at that time the response like this 
            {
                "field1": {
                    "en": "English translation",
                    "it": "Italian translation",
                    "pl": "Polish translation",
                    ...
                },
                "field2": {
                    "en": ["Translated item 1", "Translated item 2"],
                    "it": ["Translated item 1", "Translated item 2"],
                    "pl": ["Translated item 1", "Translated item 2"],
                    ...
                }
            }
            """
        user_prompt = f"Translate all content in this JSON object into the specified languages. Ensure each translation sounds natural and fluent: {json.dumps(content_dict)}"

        response = client.chat.completions.create(
            model='gpt-4-turbo',
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt}
            ],
            response_format={"type": "json_object"}
        )
        translations = json.loads(response.choices[0].message.content)

        if model_name and object_id:
            #Fetch the Model
            ModelClass = apps.get_model('core', model_name)
            query = ModelClass.objects.get(pk=object_id)
        
            if query:
                for field in fields:
                    field_content = translations[field[0]]
                    for lang in TRANSLATED_LANGUAGES:
                        field_name = f"{field[0]}_{lang.lower()}"
                        setattr(query, field_name, field_content[lang.lower()])
                query.save()
        return "Successfully Translated"
    
    except Exception as e:
        return f"Translation error : {str(e)}"