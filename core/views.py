import json
from django.db import transaction
from django.shortcuts import render
from django.core.exceptions import ObjectDoesNotExist
from django.utils import translation
from django.db.models import Min
from rest_framework.views import APIView
from rest_framework.fields import empty
from drf_spectacular.utils import extend_schema, OpenApiExample, OpenApiParameter, OpenApiRequest, OpenApiResponse
from drf_spectacular.types import OpenApiTypes

from core.utils import response, required_field, get_lang_code, TRANSLATED_LANGUAGES
from core.task import translate_content
from core.models import *
from core.serializer import *
from core.permissions import IsOwnerOrReadOnly

VALID_LANGUAGES = [
    "English (EN)",
    "Polish (PL)",
    "Italian (IT)",
    "Arabic (AR)",
    "German (DE)",
    "Hebrew (HE)",
    "Spanish (ES)"
]

"""Dining Page Functions Start Here"""
@extend_schema(tags=['Dining Page'])
class DiningGalleryAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Wellness Page Gallery (User and Owner)",
        description="Fetch the details of the wellness page gallery.",
        parameters=[
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=f"Language code for translation. Supported languages: {', '.join(VALID_LANGUAGES)}",
                examples=[
                    OpenApiExample(
                        name="English",
                        value="EN",
                        description="Retrieve data in English"
                    ),
                    OpenApiExample(
                        name="Arabic",
                        value="AR",
                        description="Retrieve data in French"
                    )
                ],
                enum = TRANSLATED_LANGUAGES
            )
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Wellness page gallery retrieved successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Dining Page Gallery Retrieved Successfully",
                            "data": {
                                "navbar": "string",
                                "title": "string",
                                "images": [
                                    {
                                        "order": "integer",
                                        "image": "string (URL)"
                                    }
                                ]
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Unexpected error occurred.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "error": "string"
                        }
                    )
                ]
            )
        }
    )
    def get(self, request, *args, **kwargs):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query, created = PageGallery.objects.get_or_create(navbar="D")
            return response(
                success=True,
                message='Dining Page Gallery Retrieved Successfully',
                data={
                    "navbar": query.navbar,
                    "title": query.title if query.title else None,
                    "images": [
                        {
                            'order': obj.order,
                            'image': obj.image.url if obj.image else None
                        }
                        for obj in query.gallery_images.all().order_by('created_at')
                    ] if query.gallery_images.exists() else None
                }
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

            
    @extend_schema(
        summary="Update Wellness Page Gallery (User and Owner)",
        description="Update the wellness page gallery images.",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "image_count": {"type": "integer", "example":6, "description":"image count that you want to add in this page gallery"},
                    "title": {"type": "string"},
                    "main_image": {"type": "string", "format": "binary"},
                    "image_1": {"type": "string", "format": "binary"},
                    "image_2": {"type": "string", "format": "binary"},
                    "image_3": {"type": "string", "format": "binary"},
                    "image_4": {"type": "string", "format": "binary"},
                    "image_5": {"type": "string", "format": "binary"},
                    "image_6": {"type": "string", "format": "binary"},
                    # Add additional images dynamically based on image_count
                },
                "required": ["image_count"]
            }
        },
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Wellness page gallery images updated successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Dining Gallery Images Updated Successfully",
                            "data": {
                                "navbar": "string",
                                "title": "string",
                                "images": ["string (URL)", "string (URL)"]
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Unexpected error occurred.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "error": "string"
                        }
                    )
                ]
            )
        }
    )
    def post(self, request, *args, **kwargs):
        data = request.data
        image_count = required_field(data, 'image_count', "Image Count")
        try:
            query, created = PageGallery.objects.get_or_create(navbar="D")
            query.title = data.get('title', query.title)
            query.image = data.get("main_image") if hasattr(data.get("main_image"), 'read') else query.image if not created else None
            
            for num in range(1, int(image_count) + 1):
                image_file = data.get(f"image_{num}")
                if hasattr(image_file, 'read'):
                    image_obj, created = PageGalleryImage.objects.get_or_create(order=num, gallery=query)
                    image_obj.image = image_file
                    image_obj.save()
            
            query.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":query.title
            }
            translating_fields = [('title', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            return response(
                success=True,
                message="Dining Gallery Images Updated Successfully",
                data={
                    "navbar": query.navbar,
                    "title": query.title if query.title else None,
                    "images": [
                        obj.image.url for obj in query.gallery_images.all().order_by('created_at')
                    ] if query.gallery_images.exists() else None
                }
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

@extend_schema(tags=["Dining Page"])
class DiningSectionOneAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    @extend_schema(
        summary="Retrieve Dining Section One Details (User and Owner)",
        description="Fetch the details of dining section one (S1), including section details and dining menu items.",
        parameters=[
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=f"Language code for translation. Supported languages: {', '.join(VALID_LANGUAGES)}",
                examples=[
                    OpenApiExample(
                        name="English",
                        value="EN",
                        description="Retrieve data in English"
                    ),
                    OpenApiExample(
                        name="Arabic",
                        value="AR",
                        description="Retrieve data in French"
                    )
                ],
                enum = TRANSLATED_LANGUAGES
            )
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Dining Section One details retrieved successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Section One Retrieved Successfully",
                            "data": {
                                "section": "string",
                                "title": "string",
                                "description": "string",
                                "image": "string (URL)",
                                "file": "string (URL)",
                                "menu": [
                                    {
                                        "id": "integer",
                                        "menu_time": "string",
                                        "menu_code": "string",
                                        "footer": "string",
                                        "items": [
                                            {
                                                "id": "integer",
                                                "title": "string",
                                                "description": "string"
                                            }
                                        ]
                                    }
                                ]
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Invalid language code or other error.",
                examples=[
                    OpenApiExample(
                        name="Invalid Language Code",
                        value={
                            "success": False,
                            "message": "Invalid language code. Supported languages: en, fr, es"
                        }
                    ),
                    OpenApiExample(
                        name="General Error",
                        value={
                            "success": False,
                            "message": "An unexpected error occurred."
                        }
                    )
                ]
            )
        }
    )
    
    def get(self, request, *args, **kwargs):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query, created = Dining.objects.get_or_create(section='S1')

            res_data = {
                "section": 'S1',
                "title": query.title,
                "description": query.description,
                "image": query.image.url if query.image else None,
                "file": query.file.url if query.file else None,
                "menu": [
                    {
                        "id": menu.pk,
                        "menu_time": menu.translated_menu_time[menu.menu_time].get(lang_param.lower()),
                        "menu_code": menu.menu_time,
                        "footer": menu.footer,
                        "items": [
                            {
                                "id": item.pk,
                                "title": item.title,
                                "description": item.description
                            }
                            for item in menu.section_items.all().order_by("created_at")
                        ]
                    }
                    for menu in query.dining_section.all().order_by("created_at")
                ]
            }

            return response(
                success=True,
                message="Section One Retrieved Successfully",
                data=res_data
            )
        except Dining.DoesNotExist:
            return response(
                success=False,
                message="Dining Object Does Not Exist"
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
            
    @extend_schema(
        summary="Update Dining Section One Details (Owner)",
        description="Update the details of dining section one (S1), including title, description, image, and file.",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title of the dining section."},
                    "description": {"type": "string", "description": "Description of the dining section."},
                    "image": {"type": "string", "format": "binary", "description": "Image file for the dining section."},
                    "file": {"type": "string", "format": "binary", "description": "File for the dining section."}
                },
                "required": []
            }
        },
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Dining Section One updated successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Dining Section One Updated Successfully"
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Unexpected error occurred.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "error": "string"
                        }
                    )
                ]
            )
        }
    )
    
    def post(self, request, *args, **kwargs):
        data = request.data
        
        try:
            query, created = Dining.objects.get_or_create(section='S1')
            query.title = data.get('title', query.title)
            query.description = data.get('description', query.description)
            query.image = data.get('image') if hasattr(data.get('image'), 'read') else query.image
            query.file = data.get('file') if hasattr(data.get('file'), 'read') else query.file
            query.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":query.title,
                "description":query.description
            }
            translating_fields = [('title', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            return response(
                success=True,
                message="Dining Section One Updated Successfully"
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

@extend_schema(tags=["Dining Page"])
class DiningSectionOneItemAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Section One Details (User and Owner)",
        description="Time parameter representing the dining menu: [BF (Breakfast), L (Lunch), D (Dinner)]",
        parameters=[
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=f"Language code for translation. Supported languages: {', '.join(VALID_LANGUAGES)}",
                examples=[
                    OpenApiExample(
                        name="English",
                        value="EN",
                        description="Retrieve data in English"
                    ),
                    OpenApiExample(
                        name="Arabic",
                        value="AR",
                        description="Retrieve data in French"
                    )
                ],
                enum = TRANSLATED_LANGUAGES,
            )
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Section One details retrieved successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Section One Retrieved Successfully",
                            "data": {
                                "id": 1,
                                "section": "Section 1",
                                "menu_time": "Breakfast",
                                "menu_time_code": "BF",
                                "footer": "Sample footer",
                                "items": [
                                    {
                                        "id": 101,
                                        "title": "Pancakes",
                                        "description": "Fluffy pancakes with syrup."
                                    }
                                ]
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Invalid time parameter.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "Time Params Must be [BF(Break Fast), L(Lunch), D(Dinner)]"
                        }
                    )
                ]
            )
        }
    )
    
    def get(self, request, time):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        if time.upper() not in ['BF', 'L', 'D']:
            return response(
                success=False,
                message='Time Params Must be [BF(Break Fast), L(Lunch), D(Dinner)]'
            )
        try:
            section_obj, created = Dining.objects.get_or_create(section='S1')
            query, created = DiningSection.objects.get_or_create(section=section_obj, menu_time=time.upper())
            
            res_data = {
                "id": query.pk,
                "section": query.section.get_section_display() if query.section else None,
                "menu_time": query.translated_menu_time[query.menu_time].get(lang_param.lower()),
                "menu_time_code": query.menu_time,
                "footer": query.footer,
                "items": [
                    {
                        "id": item.pk,
                        "title": item.title,
                        "description": item.description
                    }
                    for item in query.section_items.all()
                ]
            }
            
            return response(
                success=True,
                message='Section One Retrieved Successfully',
                data=res_data
            )
        except Dining.DoesNotExist:
            return response(
                success=False,
                message='Dining Object Does Not Exist'
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

    
    @extend_schema(
        summary="Update Section One Details (Owner)",
        description="Time parameter representing the dining menu: [BF (Breakfast), L (Lunch), D (Dinner)]",
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "footer": {
                        "type": "string",
                        "description": "Footer content for the dining section.",
                        "example": "Updated footer content."
                    },
                    "items": {
                        "type": "array",
                        "description": "List of items to update in the dining section.",
                        "items": {
                            "type": "object",
                            "properties": {
                                "title": {
                                    "type": "string",
                                    "description": "Title of the item.",
                                    "example": "Updated Item 1"
                                },
                                "description": {
                                    "type": "string",
                                    "description": "Description of the item.",
                                    "example": "Updated description for item 1."
                                }
                            }
                        }
                    }
                },
                "required": ["footer", "items"]
            }
        },
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Dining Section One updated successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Dining Section One Items Updated Successfully"
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Invalid time parameter or other error.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "Time Params Must be [BF(Break Fast), L(Lunch), D(Dinner)]"
                        }
                    )
                ]
            )
        }
    )
    
    def post(self, request, time):
        data = request.data
        if time.upper() not in ['BF', 'L', 'D']:
            return response(
                success=False,
                message='Time Params Must be [BF(Break Fast), L(Lunch), D(Dinner)]'
            )
        try:
            section_obj, created = Dining.objects.get_or_create(section='S1')
            query, created = DiningSection.objects.get_or_create(section=section_obj, menu_time=time.upper())
            query.footer = data.get('footer', query.footer)
            translated_message = 'Failed to Translate'
            items_data = data.get('items', [])
            if items_data:
                DiningSectionItem.objects.filter(time=query).delete()
                for item in items_data:
                    item_query = DiningSectionItem.objects.create(
                        title=item.get('title', None),
                        description=item.get('description', None),
                        time=query
                    )
                    translating_data = {
                        "title":item_query.title,
                        "description":item_query.description
                    }
                    
                    #Translate Content Into Specific Languages
                    translating_fields = [('title', 'str'), ('description', 'str')]
                    translate_content.delay(translating_data, translating_fields, item_query._meta.model_name, item_query.pk)
                    
            query.save()
            
            #Translate Content Into Specific Languages
            translating_fields = [('footer', 'str')]
            translating_data = {
                "footer":query.footer
            }
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            return response(
                success=True,
                message='Dining Section One Items Updated Successfully'
            )

        except Dining.DoesNotExist:
            return response(success=False, message='Dining Object Does Not Exist')
        except Exception as e:
            return response(success=False, message=str(e))

@extend_schema(tags=["Dining Page"])
class DiningSectionTwoAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Dining Section Two Item Details (User and Owner)",
        description="Fetch the details of dining section two (S2), including its title, image, file, and associated items.",
        parameters=[
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=f"Language code for translation. Supported languages: {', '.join(VALID_LANGUAGES)}",
                examples=[
                    OpenApiExample(
                        name="English",
                        value="EN",
                        description="Retrieve data in English"
                    ),
                    OpenApiExample(
                        name="Arabic",
                        value="AR",
                        description="Retrieve data in French"
                    )
                ],
                enum = TRANSLATED_LANGUAGES
            )
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Dining Section Two details retrieved successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Dining Section Two Item Details Retrieved Successfully",
                            "data": {
                                "title": "Dining Section Title",
                                "image": "Image URL",
                                "file": "File URL",
                                "items": [
                                    {
                                        "id": 1,
                                        "title": "Item 1",
                                        "description": "Description for Item 1"
                                    },
                                    {
                                        "id": 2,
                                        "title": "Item 2",
                                        "description": "Description for Item 2"
                                    }
                                ]
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Error occurred while fetching Dining Section Two details.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "Dining Object Does Not Exist"
                        }
                    )
                ]
            )
        }
    )
    def get(self, request, *args, **kwargs):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query, created = Dining.objects.get_or_create(section='S2')

            res_data = {
                "title": query.title,
                "image": query.image.url if query.image else None,
                "file": query.file.url if query.file else None,
                "items": [
                    {
                        "id": item.pk,
                        "title": item.title,
                        "description": item.description
                    }
                    for item in query.dining_section.filter(menu_time='BAR')
                ]
            }

            return response(
                success=True,
                message="Dining Section Two Item Details Retrieved Successfully",
                data=res_data
            )

        except ObjectDoesNotExist:
            return response(
                success=False,
                message="Dining Object Does Not Exist"
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

            
    @extend_schema(
        summary="Update Dining Section Two Details (Owner)",
        description="Update the details of Dining Section Two, including title, image, file, and items.",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title of the section.", "example": "New Dining Section Title"},
                    "image": {"type": "string", "format": "binary", "description": "Image file for the section."},
                    "file": {"type": "string", "format": "binary", "description": "File upload for the section."},
                    "items": {
                        "type": "string",
                        "description": "JSON string representing a list of items, where each item includes a title and description.",
                        "example": '[{"title": "Item 1", "description": "Description for item 1"}, {"title": "Item 2", "description": "Description for item 2"}]'
                    }
                },
                "required": ["title", "items"]
            }
        },
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Dining Section Two updated successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Dining Section Two Updated Successfully"
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Error occurred while updating Dining Section Two.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "Error message."
                        }
                    )
                ]
            )
        }
    )
    def post(self, request, *args, **kwargs):
        data = request.data
        
        try:
            query, created = Dining.objects.get_or_create(section='S2')
            query.title = data.get('title', query.title)
            query.image = data.get('image') if hasattr(data.get('image'), 'read') else query.image
            query.file = data.get('file') if hasattr(data.get('file'), 'read') else query.file

            items_data = json.loads(data.get('items', '[]'))  # Safely parse items
            if items_data:
                DiningSection.objects.filter(menu_time='BAR', section=query).delete()
                for item in items_data:
                    item_query = DiningSection.objects.create(
                        menu_time='BAR',
                        section=query,
                        title=item.get('title', None),
                        description=item.get('description', None)
                    )
                    translating_data = {
                        "title":item_query.title,
                        "description":item_query.description
                    }
                    
                    #Translate Content Into Specific Languages
                    translating_fields = [('title', 'str'), ('description', 'str')]
                    translate_content.delay(translating_data, translating_fields, item_query._meta.model_name, item_query.pk)
                    
            query.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":query.title
            }
            translating_fields = [('title', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            return response(
                success=True,
                message="Dining Section Two Updated Successfully"
            )

        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
        
@extend_schema(tags=["Dining Page"])
class DiningSectionThreeAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    @extend_schema(
        summary="Retrieve Dining Section Three Details (User and Owner)",
        description="Fetch the details of dining section three (S3), including section name, title, description, and associated items.",
        parameters=[
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=f"Language code for translation. Supported languages: {', '.join(VALID_LANGUAGES)}",
                examples=[
                    OpenApiExample(
                        name="English",
                        value="EN",
                        description="Retrieve data in English"
                    ),
                    OpenApiExample(
                        name="Arabic",
                        value="AR",
                        description="Retrieve data in French"
                    )
                ],
                enum = TRANSLATED_LANGUAGES
            )
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Dining Section Three details retrieved successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Section Three Retrieved Successfully",
                            "data": {
                                "section": "Section Three Display Name",
                                "title": "Dining Section Title",
                                "description": "Section description here",
                                "items": [
                                    {
                                        "id": 1,
                                        "title": "Item Title 1",
                                        "description": "Item Description 1",
                                        "image": "Image URL"
                                    },
                                    {
                                        "id": 2,
                                        "title": "Item Title 2",
                                        "description": "Item Description 2",
                                        "image": "Image URL"
                                    }
                                ]
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Error occurred while fetching Dining Section Three details.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "str"
                        }
                    )
                ]
            )
        }
    )
    def get(self, request, *args, **kwargs):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query, created = Dining.objects.get_or_create(section="S3")

            res_data = {
                "section": query.get_section_display(),
                "title": query.title,
                "description": query.description,
                "items": [
                    {
                        "id": item.pk,
                        "title": item.title,
                        "description": item.description,
                        "image": item.image.url if item.image else None
                    }
                    for item in query.dining_section.all().order_by('created_at')
                ]
            }

            return response(
                success=True,
                message="Section Three Retrieved Successfully",
                data=res_data
            )

        except Dining.DoesNotExist:
            return response(
                success=False,
                message="Dining Object Does Not Exist"
            )

        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

            
    @extend_schema(
        summary="Update Dining Section Three Details (Owner)",
        description="Update the title and description of Dining Section Three (S3).",
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Title of the section."
                    },
                    "description": {
                        "type": "string",
                        "description": "Description of the section."
                    }
                },
                "required": ["title", "description"]
            }
        },
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Dining Section Three updated successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Section Three Updated Successfully"
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Error occurred while updating Dining Section Three.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "Error message here"
                        }
                    )
                ]
            )
        }
    )
    def post(self, request, *args, **kwargs):
        data = request.data
        
        try:
            query, created = Dining.objects.get_or_create(section="S3")
            
            query.title = data.get('title', query.title)
            query.description = data.get('description', query.description)
            query.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":query.title,
                "description": query.description
            }
            translating_fields = [('title', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            return response(
                success=True,
                message="Section Three Updated Successfully"
            )
        
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

@extend_schema(tags=["Dining Page"])        
class DiningSectionThreeItemAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Dining Section Three Item (User and Owner)",
        description="Fetch the details of Dining Section Three Item.",
        parameters=[
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=f"Language code for translation. Supported languages: {', '.join(VALID_LANGUAGES)}",
                examples=[
                    OpenApiExample(
                        name="English",
                        value="EN",
                        description="Retrieve data in English"
                    ),
                    OpenApiExample(
                        name="Arabic",
                        value="AR",
                        description="Retrieve data in French"
                    )
                ],
                enum = TRANSLATED_LANGUAGES
            )
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Section Three Item Retrieved Successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Section Three Item Retrieved Successfully",
                            "data": {
                                "id": 1,
                                "title": "Section Title",
                                "description": "Description of the section",
                                "image": "http://example.com/image.jpg"
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Error occurred while retrieving the section item.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "Error message here"
                        }
                    )
                ]
            )
        }
    )
    def get(self, request, pk):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            section_obj, created = Dining.objects.get_or_create(section="S3")
            query = DiningSection.objects.get(id=pk, section=section_obj)
            res_data = {
                "id": query.pk,
                "title": query.title,
                "description": query.description,
                "image": query.image.url if query.image else None
            }

            return response(
                success=True,
                message="Section Three Item Retrieved Successfully",
                data=res_data
            )

        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )


    @extend_schema(
        summary="Update Dining Section Three Item (Owner)",
        description="Update the title, description, and image of Dining Section Three Item.",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title of the section."},
                    "description": {
                        "type": "object", "description": "Description of the section.",
                        "properties":[]
                    },
                    "image": {"type": "string", "format": "binary", "description": "Image of the section."}
                }
            }
        },
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Section Three Item Updated Successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Section Three Item Updated Successfully",
                            "data": {
                                "id": 1,
                                "title": "Updated Title",
                                "description": "Updated Description",
                                "image": "Image URL"
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Error occurred while updating the section item.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "Error message here"
                        }
                    )
                ]
            )
        }
    )
    def post(self, request, pk):
        data = request.data
        try:
            section_obj, created = Dining.objects.get_or_create(section="S3")
            query = DiningSection.objects.get(id=pk, section=section_obj)
            query.title = data.get('title', query.title)
            query.description = json.loads(data.get('description', query.description))
            query.image = data.get('image') if hasattr(data.get('image'), 'read') else query.image
            query.save()

            #Translate Content Into Specific Languages
            translating_data = {
                "title":query.title,
                "description": query.description
            }
            translating_fields = [('title', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            res_data = {
                "id": query.pk,
                "title": query.title,
                "description": query.description,
                "image": query.image.url if query.image else None
            }

            return response(
                success=True,
                message="Section Three Item Updated Successfully",
                data=res_data
            )

        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

@extend_schema(tags=["Dining Page"])
class DiningSectionFourAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Dining Section Four Details (User and Owner)",
        description="Fetch the details of Dining Section Four (S4).",
        parameters=[
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=f"Language code for translation. Supported languages: {', '.join(VALID_LANGUAGES)}",
                examples=[
                    OpenApiExample(
                        name="English",
                        value="EN",
                        description="Retrieve data in English"
                    ),
                    OpenApiExample(
                        name="Arabic",
                        value="AR",
                        description="Retrieve data in French"
                    )
                ],
                enum = TRANSLATED_LANGUAGES
            )
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Dining Section Four Retrieved Successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Section Four Retrieved Successfully",
                            "data": {
                                "section": "string",
                                "title": "string",
                                "description": "string",
                                "items": [
                                    {
                                        "id": 1,
                                        "menu_time": "string",
                                        "menu_time_code": "string",
                                        "image": "Image URL",
                                        "footer": "string",
                                        "description": "string"
                                    }
                                ]
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Error occurred while retrieving Dining Section Four.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "Error message here"
                        }
                    )
                ]
            )
        }
    )
    def get(self, request, *args, **kwargs):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query, created = Dining.objects.get_or_create(section="S4")
            res_data = {
                "section": query.get_section_display(),
                "title": query.title,
                "description": query.description,
                "items": [
                    {
                        "id": item.pk,
                        "menu_time": item.translated_menu_time[item.menu_time].get(lang_param.lower()),
                        "menu_time_code": item.menu_time,
                        "image": item.image.url if item.image else None,
                        "footer": item.footer,
                        "description": item.description_text
                    }
                    for item in query.dining_section.all().order_by('created_at')
                ]
            }

            return response(
                success=True,
                message="Section Four Retrieved Successfully",
                data=res_data
            )

        except Dining.DoesNotExist:
            return response(
                success=False,
                message="Dining Object Does Not Exist"
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

    
    @extend_schema(
        summary="Update Dining Section Four Details (Owner)",
        description="Update the title and description of Dining Section Four (S4).",
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title of the section."},
                    "description": {"type": "string", "description": "Description of the section."}
                },
                "required": ["title", "description"]
            }
        },
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Dining Section Four updated successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Section Four Updated Successfully"
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Error occurred while updating Dining Section Four.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "Error message here"
                        }
                    )
                ]
            )
        }
    )
    def post(self, request, *args, **kwargs):
        data = request.data
        try:
            query, created = Dining.objects.get_or_create(section="S4")
            
            query.title = data.get('title', query.title)
            query.description = data.get('description', query.description)
            query.save()
            
            #Translate Content Into Specific Languge
            translating_data = {
                "title":query.title,
                "description": query.description
            }
            translating_fields = [('title', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)

            return response(
                success=True,
                message="Section Four Updated Successfully"
            )

        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
          
@extend_schema(tags=["Dining Page"])      
class DiningSectionFourItemAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Dining Section Four Item Details",
        description="Fetch details of a specific Dining Section Four (S4) Item based on the time of day (BF, L, D, TT).",
        parameters=[
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=f"Language code for translation. Supported languages: {', '.join(VALID_LANGUAGES)}",
                examples=[
                    OpenApiExample(
                        name="English",
                        value="EN",
                        description="Retrieve data in English"
                    ),
                    OpenApiExample(
                        name="Arabic",
                        value="AR",
                        description="Retrieve data in French"
                    )
                ],
                enum = TRANSLATED_LANGUAGES
            )
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Dining Section Four item details retrieved successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Dining Section Four Item Details Retrieved Successfully",
                            "data": {
                                "id": 1,
                                "menu_time": "Breakfast",
                                "menu_time_code": "BF",
                                "image": "Image URL",
                                "footer": "Enjoy your meal!",
                                "description": "string"
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Error occurred due to invalid time parameter.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "Time Params Must be [BF(Break Fast), L(Lunch), D(Dinner), TT(Tea Time)]"
                        }
                    )
                ]
            ),
            404: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Error occurred due to missing Dining Section.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "Dining Object Does Not Exist"
                        }
                    )
                ]
            )
        }
    )
    def get(self, request, time):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        if time.upper() not in ['BF', 'L', 'D', 'TT']:
            return response(
                success=False,
                message='Time Params Must be [BF(Break Fast), L(Lunch), D(Dinner), TT(Tea Time)]'
            )
        try:
            section_obj, created = Dining.objects.get_or_create(section='S4')
            query, created = DiningSection.objects.get_or_create(section=section_obj, menu_time=time.upper())
            res_data = {
                "id": query.pk,
                "menu_time": query.translated_menu_time[query.menu_time].get(lang_param.lower()),
                "menu_time_code": query.menu_time,
                "image": query.image.url if query.image else None,
                "footer": query.footer,
                "description": query.description_text
            }

            return response(
                success=True,
                message='Dining Section Four Item Details Retrieved Successfully',
                data=res_data
            )

        except ObjectDoesNotExist:
            return response(
                success=False,
                message='Dining Object Does Not Exist'
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

            
    @extend_schema(
        summary="Update Dining Section Four Item Details",
        description="Update the description, footer, and image of a specific Dining Section Four (S4) Item based on the time of day (BF, L, D, TT).",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "description_text": {"type": "string", "description": "Description of the section item."},
                    "footer": {"type": "string", "description": "Footer text for the section item."},
                    "image": {"type": "string", "format": "binary", "description": "Image file for the section item."}
                },
                "required": []
            }
        },
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Dining Section Four item details updated successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Dining Section Four Item Details Updated Successfully"
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Error occurred due to invalid time parameter.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "Time Params Must be [BF(Break Fast), L(Lunch), D(Dinner), TT(Tea Time)]"
                        }
                    )
                ]
            ),
            404: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Error occurred due to missing Dining Section.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "Dining Object Does Not Exist"
                        }
                    )
                ]
            )
        }
    )
    def post(self, request, time):
        data = request.data
        if time.upper() not in ['BF', 'L', 'D', 'TT']:
            return response(
                success=False,
                message='Time Params Must be [BF(Break Fast), L(Lunch), D(Dinner), TT(Tea Time)]'
            )
        try:
            section_obj, created = Dining.objects.get_or_create(section='S4')
            query = DiningSection.objects.get(section=section_obj, menu_time=time.upper())
            query.description_text = data.get('description_text', query.description_text)
            query.footer = data.get('footer', query.footer)
            query.image = data.get('image') if hasattr(data.get('image'), 'read') else query.image
            query.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "description_text":query.description_text,
                "footer": query.footer
            }
            translating_fields = [('description_text', 'str'), ('footer', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            return response(
                success=True,
                message='Dining Section Four Item Details Updated Successfully'
            )

        except ObjectDoesNotExist:
            return response(
                success=False,
                message='Dining Object Does Not Exist'
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

"""Dining Page Functions End Here"""

"""Wellness Page Functions Start Here"""

@extend_schema(tags=["Wellness Page"])
class WellnessPageGalleryAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Wellness Page Gallery (User and Owner)",
        description="Fetch the details of the wellness page gallery.",
        responses={
            200: {
                "example": {
                    "success": True,
                    "message": "Wellness Page Gallery Retrieved Successfully",
                    'status':"200",
                    "data": {
                        "navbar": "W",
                        "title": "Spa & retreat",
                        "images": [
                            {
                                "order": "int",
                                "image": "Image URL"
                            },
                            {
                                "order": "int",
                                "image": "Image URL"
                            }
                        ]
                    }
                }
            },
            400:{
                "example": {
                    "success": False,
                    "message": "An unexpected error occurred.",
                    'status':"400",
                }
            }
            
        },
        methods=["GET"],
    )
    
    def get(self, request):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query, created = PageGallery.objects.get_or_create(navbar='W')
            return response(
                success=True,
                message='Page Gallery Retrieved Successfully',
                data={
                    "navbar":query.navbar,
                    "title":query.title if query.title else None,
                    "images":[
                        {
                            'order':obj.order,
                            'image':obj.image.url if obj.image else None
                        }
                        for obj in query.gallery_images.all().order_by('created_at')
                    ] if query.gallery_images.exists() else None
                }
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
            
    @extend_schema(
        summary="Update Wellness Page Gallery (Owner)",
        description="Update the details of the wellness page gallery.",
        request= {
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "image_count": {"type": "integer", "example":6, "description":"image count that you want to add in this page gallery"},
                    "title": {"type": "string"},
                    "main_image": {"type": "string", "format": "binary"},
                    "image_1": {"type": "string", "format": "binary"},
                    "image_2": {"type": "string", "format": "binary"},
                    "image_3": {"type": "string", "format": "binary"},
                    "image_4": {"type": "string", "format": "binary"},
                    "image_5": {"type": "string", "format": "binary"},
                    "image_6": {"type": "string", "format": "binary"},
                    # Add additional images dynamically based on image_count
                },
                "required": ["image_count"]
            }
        },
        responses={
            200: {
                "example": {
                    "success": True,
                    "message": "Wellness Page Gallery Retrieved Successfully",
                    'status':"200",
                    "data": {
                        "navbar": "W",
                        "title": "Spa & retreat",
                        "images": [
                            {
                                "order": "int",
                                "image": "Image URL"
                            },
                            {
                                "order": "int",
                                "image": "Image URL"
                            }
                        ]
                    }
                }
            },
            400:{
                "example": {
                    "success": False,
                    "error": "An unexpected error occurred.",
                    "status": "400"
                }
            }
            
        },
        methods=["POST"],
    )
    def post(self, request):
        
        data = request.data
        
        try:
            query = PageGallery.objects.get(navbar='W')
            query.title = data.get('title', query.title)
            images_count = data.get('image_count')
            if not images_count:
                return response(
                    success=False,
                    message='Image Count is Required'
                )
            query.save()
            for count in range(1, int(images_count)+1):
                image = data.get(f'image_{count}')
                if hasattr(image, 'read'):
                    image_obj, created = PageGalleryImage.objects.get_or_create(gallery=query, order=count)
                    image_obj.image = image if hasattr(image, 'read') else image_obj.image
                    image_obj.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":query.title
            }
            translating_fields = [('title', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            return response(
                success=True,
                message='Page Gallery Updated Successfully',
                data={
                    "navbar":query.navbar,
                    "title":query.title if query.title else None,
                    "images":[
                        obj.image.url for obj in query.gallery_images.all().order_by('created_at')
                    ] if query.gallery_images.exists() else None
                }
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

@extend_schema(tags=["Wellness Page"])
class WellnessSectionOneAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Wellness Section One Details (User and Owner)",
        description="Fetch the details of the wellness section one.",
        responses={
            200: {
                "example": {
                    "success": True,
                    "message": "Section One Data Retrieved Successfully",
                    "data": {
                        "section": "S1",
                        "title": "string",
                        "description": "string",
                        "image": "Image URL",
                        "url": "str"
                    }
                }
            },
            400: {
                "example": {
                    "success": False,
                    "message": "An unexpected error occurred."
                }
            }
        },
        methods=["GET"],
    )
    
    def get(self, request):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        try:
            query, created = Wellness.objects.get_or_create(section='S1')
            res_data = {
                "section":query.get_section_display(),
                "title":query.title,
                "description":query.description,
                "image":query.image.url if query.image else None,
                "url":query.url if query.url else None,
                "details":[
                    {
                        "id":obj.pk,
                        "title":obj.title,
                        "description":obj.description
                    }
                    for obj in query.wellness_section_one.all().order_by('created_at')
                ]
            }
            return response(
                success=True,
                message='Section One Data Retrieved Successfully',
                data=res_data
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
    
    @extend_schema(
        summary="Update Wellness Section One Details (Owner)",
        description="Update the details of the wellness section one.",
        request= {
            "multipart/form-data": {
                "example": {
                    "title": "(str)",
                    "description": "(str)",
                    "image": "Image File",
                    "url": "str"
                }
            }
        },
        responses={
            200: {
                "example": {
                    "success": True,
                    "message": "Section One Data Updated Successfully"
                }
            },
            400: {
                "example": {
                    "success": False,
                    "message": "An unexpected error occurred."
                }
            }
        },
        methods=["POST"],
    )
    
    def post(self, request):
        data = request.data
        try:
            query= Wellness.objects.get(section='S1')
            query.title = data.get('title', query.title)
            query.description = data.get('description', query.description)
            image = data.get('image')
            if hasattr(image, 'read'):
                query.image = image
            query.url = data.get('url', query.url)
            query.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":query.title,
                "description": query.description
            }
            translating_fields = [('title', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            return response(
                success=True,
                message='Section One Data Updated Successfully'
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
            
@extend_schema(tags=["Wellness Page"])
class WellnessSectionOneItemAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Wellness Section One Item Details (Owner)",
        description="Fetch the details of the wellness section one item.",
        responses={
            200: {
                "example": {
                    "success": True,
                    "message": "Section One Item Retrieved Successfully",
                    "data": {
                        "id": "int",
                        "title": "string",
                        "description": "string"
                    }
                }
            },
            400: {
                "example": {
                    "success": False,
                    "message": "An unexpected error occurred."
                }
            }
        },
    )
    
    def get(self, request):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query = WellnessSectionOne.objects.filter(section__section='S1')
            res_data = [
                {
                    "id":obj.pk,
                    "title":obj.title,
                    "description":obj.description
                }
                for obj in query
            ]
            return response(
                success=True,
                message='Section One Item Retrieved Successfully',
                data=res_data
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
    
    @extend_schema(
        summary="Update Wellness Section One Item Details (Owner)",
        description="Update the details of the wellness section one item.",
        request={
            "application/json": {
                "example": {
                    "items": [
                        {
                            "title": "string",
                            "description": "string"
                        },
                        {
                            "title": "string",
                            "description": "string"
                        }
                    ]
                }
            }
        },
        responses={
            200: {
                "example": {
                    "success": True,
                    "message": "Section One Item Updated Successfully"
                }
            },
            400: {
                "example": {
                    "success": False,
                    "error": "An unexpected error occurred."
                }
            }
        },
    )
            
    def post(self, request):
        
        data = request.data
        try:
            query = WellnessSectionOne.objects.filter(section__section='S1').delete()
            for item in data.get('items'):
                item_obj = WellnessSectionOne.objects.create(
                    section=Wellness.objects.get(section='S1'),
                    title=item.get('title'),
                    description=item.get('description')
                )
                
                #Translate Content Into Specific Languages
                translating_data = {
                    "title":item_obj.title,
                    "description": item_obj.description
                }
                translating_fields = [('title', 'str'), ('description', 'str')]
                translate_content.delay(translating_data, translating_fields, item_obj._meta.model_name, item_obj.pk)
                
            return response(
                success=True,
                message='Section One Item Updated Successfully'
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )    
    
#@extend_schema(tags=["Wellness Page"])
# class WellnessSectionTwoAPIView(APIView):
#    permission_classes = [IsOwnerOrReadOnly]
    
#     @extend_schema(
#         summary="Retrieve Wellness Section Two Details (User and Owner)",
#         description="Fetch the details of the wellness section two.",
#         responses={
#             200: {
#                 "example": {
#                     "success": True,
#                     "message": "Section Two Data Retrieved Successfully",
#                     "data": {
#                         "section": "S2",
#                         "title": "string",
#                         "description": "string",
#                         "image": "Image URL",
#                         "file": "File URL",
#                         "details": [
#                             {
#                                 "id": "int",
#                                 "title": "string",
#                                 "description": "string",
#                                 "image": "Image URL"
#                             }
#                         ]
#                     }
#                 }
#             },
#             400: {
#                 "example": {
#                     "success": False,
#                     "message": "An unexpected error occurred."
#                 }
#             }
#         },
#         methods=["GET"],
#     )
    
#     def get(self, request):
        
#         try:
#             query, created = Wellness.objects.get_or_create(section='S2')
#             res_data = {
#                 "section":query.get_section_display(),
#                 "title":query.title,
#                 "description":query.description,
#                 "image":query.image.url if query.image else None,
#                 "file":query.file.url if query.file else None,
#                 "details":[
#                     {
#                         "id":obj.pk,
#                         "title":obj.title,
#                         "description":obj.description,
#                         "image":obj.image.url if obj.image else None
#                     }
#                     for obj in query.wellness_section_two.all().order_by('created_at')
#                 ]
#             }
#             return response(
#                 success=True,
#                 message='Section Two Data Retrieved Successfully',
#                 data=res_data
#             )
#         except Exception as e:
#             return response(
#                 success=False,
#                 message=str(e)
#             )
    
#     @extend_schema(
#         summary="Update Wellness Section Two Details (Owner)",
#         description="Update the details of the wellness section two.",
#         request={
#             "multipart/form-data":{
#                 "example":{
#                     "title":"str",
#                     "description":"str",
#                     "image":"Image File",
#                     "file":"File",
#                 }
#             }
#         },
#         responses={
#             'example':{
            
#             },
#             400:{
#                 'example':{
#                     'success':False,
#                     'message':'An unexpected error occurred.'
#                 }
#             }
#         }
#     )
            
#     def post(self, request):
        
#         data = request.data
#         try:
#             query, created = Wellness.objects.get_or_create(section='S2')
#             query.title = data.get('title', query.title)
#             query.description = data.get('description', query.description)
#             image = data.get('image')
#             if hasattr(image, 'read'):
#                 query.image = image
#             file = data.get('file')
#             if hasattr(file, 'read'):
#                 query.file = file
#             query.save()
#             return response(
#                 success=True,
#                 message='Section Two Data Updated Successfully'
#             )
#         except Exception as e:
#             return response(
#                 success=False,
#                 message=str(e)
#             )
            
# @extend_schema(tags=["Wellness Page"])
# class WellnessSectionTwoItemAPIView(APIView):
#    permission_classes = [IsOwnerOrReadOnly]
    
#     @extend_schema(
#         summary="Retrieve Wellness Section Two Item Details (Owner)",
#         description="Fetch the details of the wellness section two item.",
#         responses={
#             200: {
#                 "example": {
#                     "success": True,
#                     "message": "Section Two Item Retrieved Successfully",
#                     "data": {
#                         "id": "int",
#                         "title": "string",
#                         "description": "string",
#                         "image": "Image URL"
#                     }
#                 }
#             },
#             400: {
#                 "example": {
#                     "success": False,
#                     "message": "An unexpected error occurred."
#                 }
#             }
#         },
#         methods=["GET"],
#     )
    
#     def get(self, request, pk):
        
#         try:
#             query = WellnessSectionTwo.objects.get(id=pk)
            
#             res_data = {
#                 'id':query.pk,
#                 'title':query.title,
#                 'description':query.description,
#                 'image':query.image.url if query.image else None
#             }
#             return response(
#                 success=True,
#                 message='Section Two Items Retrieved Successfully',
#                 data=res_data
#             )
            
#         except Exception as e:
#             return response(
#                 success=False,
#                 message=str(e)
#             )
            
#     @extend_schema(
#         summary="Update Wellness Section Two Item Details (Owner)",
#         description="Update the details of the wellness section two item.",
#         request={
#             "multipart/form-data":{
#                 "example":{
#                     "title":"str",
#                     "description":"str",
#                     "image":"Image File"
#                 }
#             }
#         },
#         responses={
#             'example':{
            
#             },
#             400:{
#                 'example':{
#                     'success':False,
#                     'message':'An unexpected error occurred.'
#                 }
#             }
#         }
#     )
            
#     def post(self, request, pk):
        
#         data = request.data
#         try:
#             query = WellnessSectionTwo.objects.get(pk=pk)
#             query.title = data.get('title', query.title)
#             query.description = json.loads(data.get('description', query.description))
#             image = data.get('image')
#             if hasattr(image, 'read'):
#                 query.image = image
#             query.save()
#             res_data = {
#                 'id':query.pk,
#                 'title':query.title,
#                 'description':query.description,
#                 'image':query.image.url if query.image else None
#             }
#             return response(
#                 success=True,
#                 message='Section Two Items Updated Successfully',
#                 data=res_data
#             )
#         except Exception as e:
#             return response(
#                 success=False,
#                 message=str(e)
#             )

@extend_schema(tags=["Wellness Page"])
class WellnessSectionThreeAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Wellness Section Three Details (User and Owner)",
        description="Fetch the details of the wellness section three.",
        responses={
            200: {
                "example": {
                    "success": True,
                    "message": "Section Three Data Retrieved Successfully",
                    "data": {
                        "section": "S3",
                        "title": "string",
                        "description": "string",
                        "details": [
                            {
                                "id": "int",
                                "title": "string",
                                "sub_title": "string",
                                "description": "string",
                                "image": "Image URL"
                            }
                        ]
                    }
                }
            },
            400: {
                "example": {
                    "success": False,
                    "message": "An unexpected error occurred."
                }
            }
        },
    )
    
    def get(self, request):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query, created = Wellness.objects.get_or_create(section='S3')
            res_data = {
                "section":query.get_section_display(),
                "title":query.title,
                "description":query.description,
                "file":query.file.url if query.file else None,
                "details":[
                    {
                        "id":obj.pk,
                        "title":obj.title,
                        "sub_title":obj.sub_title,
                        "description":obj.description,
                        "image":obj.image.url if obj.image else None
                    }
                    for obj in query.wellness_section_three.all().order_by('created_at')
                ]
            }
            return response(
                success=True,
                message='Section Three Data Retrieved Successfully',
                data=res_data
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
    
    @extend_schema(
        summary="Update Wellness Section Three Details (Owner)",
        description="Update the details of the wellness section three.",
        request={
            "multipart/form-data":{
                "type":"object",
                "properties":{
                    "title":{"type":"string","description":"title of the section three"},
                    "description":{"type":"string","description":"description of the section 3"},
                    "file":{"type":"string","format":"binary","description":"upload the menu file"}
                }
            }
        },
        responses={
            200:{
                'example':{
                    'success':True,
                    'message':'Section Three Data Updated Successfully',
                    'data':[]
                }
            },
            400:{
                'example':{
                    'success':False,
                    'error': 'an unexpected error occured'
                }
            }
        }
    )
            
    def post(self, request):
        
        data = request.data
        
        try:
            query, created = Wellness.objects.get_or_create(section='S3')
            query.title = data.get('title', query.title)
            query.description = data.get('description', query.description)
            query.file = data.get('file') if hasattr(data.get('file'), 'read') else query.file if not created else None
            query.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":query.title,
                "description": query.description
            }
            translating_fields = [('title', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            return response(
                success=True,
                message='Section Three Data Updated Successfully'
            )
            
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

@extend_schema(tags=["Wellness Page"])
class WellnessSectionThreeItemAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Wellness Section Three Item Details (Owner)",
        description="Fetch the details of the wellness section three item.",
        responses={
            200:{
                "example":{
                    "success":True,
                    "message":"Section Three Item Retrieved Successfully",
                    "data":{
                        "id":"int",
                        "title":"string",
                        "description":"string",
                        "image":"Image URL"
                    }
                }
            },
            400:{
                "example":{
                    "success":False,
                    "message":"An unexpected error occurred."
                }
            }
        }
    )
    
    def get(self, request, pk):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        try:
            query = WellnessSectionThree.objects.get(pk=pk)
            res_data = {
                'id':query.pk,
                'title':query.title,
                'description':query.description,
                'image':query.image.url if query.image else None
            }
            return response(
                success=True,
                message='Section Three Item Retrieved Successfully',
                data=res_data
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
            
    @extend_schema(
        summary="Update Wellness Section Three Item Details (Owner)",
        description="Update the details of the wellness section three item.",
        request={
            "multipart/form-data":{
                "type":"object",
                "properties":{
                    "title":{"type":"string"},
                    "description":{"type":"string","description":"send data like json format ['obj1','obj2']"},
                    "image":{"type":"string","format":"binary"}
                }
            }
        },
        responses={
            200:{
                'example':{
                    'success':True,
                    'message':'Section Three Item Updated Successfully',
                    'data':[]
                }
            },
            400:{
                'example':{
                    'success':False,
                    'error': 'an unexpected error occured'
                }
            }
        }
    )
            
    def post(self, request, pk):
        
        data = request.data
        try:
            query = WellnessSectionThree.objects.get(pk=pk)
            query.title = data.get('title', query.title)
            query.description = json.loads(data.get('description', query.description))
            image = data.get('image')
            if hasattr(image, 'read'):
                query.image = image
            query.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":query.title,
                "description": query.description
            }
            translating_fields = [('title', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            res_data = {
                'id':query.pk,
                'title':query.title,
                'sub_title':query.sub_title,
                'description':query.description,
                'image':query.image.url if query.image else None
            }
            return response(
                success=True,
                message='Section Three Item Updated Successfully',
                data=res_data
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

"""Wellness Page Functions End Here"""

"""Accommodation Page Functions Start Here"""
@extend_schema(tags=["Accommodation Page"])
class AccommodationAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Accommodation Objects (User and Owner)",
        description="Fetch the details of the accommodation objects.",
        parameters=[
            OpenApiParameter(
                name='view',
                description="Specify the id of an existing object to view",
                type=OpenApiTypes.STR,
                required=False,
                location=OpenApiParameter.QUERY
            ),
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=f"Language code for translation. Supported languages: {', '.join(VALID_LANGUAGES)}",
                examples=[
                    OpenApiExample(
                        name="English",
                        value="EN",
                        description="Retrieve data in English"
                    ),
                    OpenApiExample(
                        name="Arabic",
                        value="AR",
                        description="Retrieve data in French"
                    )
                ],
                enum = TRANSLATED_LANGUAGES
            )
        ],
        responses={
            200: {
                "example": {
                    "success": True,
                    "message": "Accommodation Objects Retrieved Successfully",
                    "data": [
                        {
                            "pk": "int",
                            "title": "string",
                            "description": "string",
                            "image": "Image URL"
                        }
                    ]
                }
            },
            400: {
                "example": {
                    "success": False,
                    "message": "An unexpected error occurred."
                }
            }
        },
    )
    
    def get(self, request):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            # Get the base query
            query = Accommodation.objects.filter(is_active=True).order_by('created_at')

            # Check for view parameter
            view_param = request.query_params.get('view', None)
            if view_param:
                if not query.filter(pk=view_param).exists():
                    return response(
                        success=False,
                        message='Accommodation Object Does Not Exist'
                    )
                query = query.filter(pk=view_param)

            # Build response data
            res_data = [
                {
                    "pk": obj.pk,
                    "index": idx,
                    "title": obj.title,
                    "description": obj.description,
                    "image": obj.image.url if obj.image else None
                }
                for idx, obj in enumerate(query, start=1)
            ]
            return response(
                success=True,
                message="Accommodation Objects Retrieved Successfully",
                data=res_data
            )
        except Accommodation.DoesNotExist:
            return response(
                success=False,
                message="Accommodation Object Does not Exist"
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

    
    @extend_schema(
        summary="Update Accommodation Object (Owner)",
        description="Update the details of the accommodation object or create a new one if 'change' is set to 'new'.",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title of the accommodation."},
                    "description": {"type": "string", "description": "Description of the accommodation."},
                    "image": {"type": "string", "format": "binary", "description": "Image file for the accommodation."}
                },
                "required": []
            }
        },
        parameters=[
            OpenApiParameter(
                name='change',
                description="Specify the id of an existing object to update, or use '0' to create a new object.",
                type=OpenApiTypes.STR,
                required=True,
                location=OpenApiParameter.QUERY
            ),
        ],
        responses={
            200: OpenApiResponse(
                description="Accommodation object updated or created successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Accommodation Object Updated Successfully",
                            "data": []
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Invalid input or error occurred.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "An unexpected error occurred"
                        }
                    )
                ]
            )
        },
        methods=['POST']
    )
    def post(self, request):
        data = request.data
        try:
            # Fetch all active accommodations
            query = Accommodation.objects.filter(is_active=True).order_by('created_at')
            title_list = [ str(pk) for pk in list(query.values_list('pk', flat=True))] + ['0']
            title_param = request.query_params.get('change')

            # Validate 'change' parameter
            if not title_param or title_param not in str(title_list):
                return response(
                    success=False,
                    message=f"Invalid 'change' parameter. Valid options are: {title_list}"
                )

            if title_param == '0':
                # Create a new accommodation
                accommodation = Accommodation.objects.create(
                    title=data.get('title'),
                    description=data.get('description'),
                    image=data.get('image') if hasattr(data.get('image'), 'read') else None
                )
                #Translate Content Into Specific Languages
                translating_data = {
                    "title":accommodation.title,
                    "description": accommodation.description
                }
                translating_fields = [('title', 'str'), ('description', 'str')]
                translate_content.delay(translating_data, translating_fields, accommodation._meta.model_name, accommodation.pk)

            # Update an existing accommodation
            accommodation = query.filter(pk=int(title_param)).first()
            if not accommodation:
                return response(
                    success=False,
                    message=f"No accommodation found with ID '{title_param}'"
                )

            accommodation.title = data.get('title', accommodation.title)
            accommodation.description = data.get('description', accommodation.description)
            if 'image' in data and hasattr(data['image'], 'read'):
                accommodation.image = data['image']
            accommodation.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":accommodation.title,
                "description": accommodation.description
            }
            translating_fields = [('title', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, accommodation._meta.model_name, accommodation.pk)

            return response(
                success=True,
                message=f"Accommodation '{accommodation.title}' details updated successfully"
            )

        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

@extend_schema(tags=["Accommodation Page"])    
class AccommodationDetailGalleryAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Accommodation Detail Gallery (User and Owner)",
        description="Fetch the details of the accommodation detail gallery.",
        parameters=[
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=f"Language code for translation. Supported languages: {', '.join(VALID_LANGUAGES)}",
                examples=[
                    OpenApiExample(
                        name="English",
                        value="EN",
                        description="Retrieve data in English"
                    ),
                    OpenApiExample(
                        name="Arabic",
                        value="AR",
                        description="Retrieve data in French"
                    )
                ],
                enum = TRANSLATED_LANGUAGES
            )
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Accommodation detail gallery retrieved successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Accommodation Detail Gallery Retrieved Successfully",
                            "data": {
                                "nav": "A",
                                "title": "string",
                                "images": [
                                    {"order": 1, "image": "Image URL"},
                                    {"order": 2, "image": "Image URL"},
                                ],
                            },
                        },
                    )
                ],
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="An unexpected error occurred.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "An unexpected error occurred.",
                        },
                    )
                ],
            ),
        },
    )
    def get(self, request, pk):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            # Retrieve the Accommodation object
            query = Accommodation.objects.get(pk=pk)
            
            # Get or create the corresponding PageGallery object
            gallery_obj, created = PageGallery.objects.get_or_create(navbar="A", accommodation=query)
            if created:
                gallery_obj.title = query.title
                gallery_obj.save()
    
            # Prepare the response data
            res_data = {
                "nav": gallery_obj.get_navbar_display(),
                "name": gallery_obj.title,
                "images": [
                    {
                        "order": img_obj.order,
                        "image": img_obj.image.url if img_obj.image else None,
                    }
                    for img_obj in gallery_obj.gallery_images.all().order_by("order")
                ],
            }

            return response(
                success=True,
                message=f"{gallery_obj.title} Gallery retrieved successfully.",
                data=res_data,
            )

        except Accommodation.DoesNotExist:
            return response(
                success=False,
                message="Accommodation with the provided ID does not exist.",
            )

        except Exception as e:
            return response(
                success=False,
                message=str(e),
            )

    
    @extend_schema(
        summary="Update Accommodation Detail Gallery (Owner)",
        description="Update the details of the accommodation detail gallery.",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "image_count": {"type": "integer", "example":6, "description":"image count that you want to add in this page gallery"},
                    "title": {"type": "string"},
                    "main_image": {"type": "string", "format": "binary"},
                    "image_1": {"type": "string", "format": "binary"},
                    "image_2": {"type": "string", "format": "binary"},
                    "image_3": {"type": "string", "format": "binary"},
                    "image_4": {"type": "string", "format": "binary"},
                    "image_5": {"type": "string", "format": "binary"},
                    "image_6": {"type": "string", "format": "binary"},
                    # Add additional images dynamically based on image_count
                },
                "required": ["image_count"]
            }
        },
        responses={
            200:{
                'example':{
                    'success':True,
                    'message':'Accommodation Detail Gallery Updated Successfully',
                    'data':[]
                }
            },
            400:{
                'example':{
                    'success':False,
                    'error': 'an unexpected error occured'
                }
            }
        }
    )
    
    def post(self, request, pk):
        
        data = request.data
        
        image_count = required_field(data, 'image_count', 'Image Count')
        try:
            query = Accommodation.objects.get(pk=pk)
            gallery_obj, created = PageGallery.objects.get_or_create(navbar="A", accommodation=query)
            if created:
                gallery_obj.title = query.title
                gallery_obj.save()
            gallery_obj.title = data.get('title', gallery_obj.title).upper()
            
            for num in range(1, int(image_count)+1):
                print(num)
                image = data.get(f'image_{num}')
                if image and hasattr(image, 'read'):
                    obj, created = PageGalleryImage.objects.get_or_create(gallery=gallery_obj, order=num)
                    obj.image = image
                    obj.save()
            gallery_obj.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":gallery_obj.title,
            }
            translating_fields = [('title', 'str')]
            translate_content.delay(translating_data, translating_fields, gallery_obj._meta.model_name, gallery_obj.pk)
            
            res_data = {
                "nav":gallery_obj.get_navbar_display(),
                "name":gallery_obj.title,
                "images":[
                    {
                       "order":img_obj.order,
                       "image":img_obj.image.url if img_obj.image else None 
                    }
                    for img_obj in gallery_obj.gallery_images.all()
                ]
            }
            return response(
                success=True,
                message=f'{query.title} Gallery Updated Succefully',
                data = res_data
            )
            
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

@extend_schema(tags=["Accommodation Page"])    
class AccommodationDetailAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Accommodation Detail Data (User and Owner)",
        description="Fetch the details of the accommodation detail data.",
        parameters=[
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=f"Language code for translation. Supported languages: {', '.join(VALID_LANGUAGES)}",
                examples=[
                    OpenApiExample(
                        name="English",
                        value="EN",
                        description="Retrieve data in English"
                    ),
                    OpenApiExample(
                        name="Arabic",
                        value="AR",
                        description="Retrieve data in French"
                    )
                ],
                enum = TRANSLATED_LANGUAGES
            )
        ],
        responses={
            200: {
                "example": {
                    "success": True,
                    "message": "Accommodation Detail Data Retrieved Successfully",
                    "data": {
                        "pk": "int",
                        "title": "string",
                        "description": "string",
                        "footer": "string",
                        "url": "URL",
                        "details": [
                            {
                                "pk": "int",
                                "title": "string",
                                "description": "string",
                                "footer": "string",
                                "image": "Image URL"
                            }
                        ]
                    }
                }
            },
            400: {
                "example": {
                    "success": False,
                    "message": "An unexpected error occurred."
                }
            }
        },
    )
    def get(self, request, pk):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query = Accommodation.objects.get(pk=pk)
            detail_obj = AccommodationDetail.objects.get_or_create(accommodation=query)[0]
            res_data = {
                "accommodation_id":query.pk,
                "pk":detail_obj.pk,
                "title":detail_obj.title,
                "description":detail_obj.description,
                "footer":detail_obj.sub_description,
                "url":detail_obj.url,
                "details":[
                    {
                        "pk":obj.pk,
                        "title":obj.title,
                        "description":obj.description,
                        "footer":obj.sub_description,
                        "image":obj.image.url if obj.image else None
                    }
                    for obj in detail_obj.accommodation_detail_item.all().order_by('created_at')
                ]
                
            }
            return response(
                success=True,
                message=f"{query.title} Detail Data Retrieved Succefully",
                data=res_data
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
    
    @extend_schema(
        summary="Update Accommodation Detail Data (Owner)",
        description="Update the details of the accommodation detail data.",
        request={
            "application/json":{
                "type":"object",
                "properties":{
                    "title":{"type":"string"},
                    "description":{"type":"object", "description": 'Send the data like this: ["obj1", "obj2", "obj3", "obj4"]'},
                    "footer":{"type":"object", "description": 'Send the data like this: ["obj1", "obj2", "obj3", "obj4"]'},
                    "url":{"type":"string",}
                }
            }
        },
        responses={
            200:{
                'example':{
                    'success':True,
                    'message':'Accommodation Detail Data Updated Successfully',
                    'data':[]
                }
            },
            400:{
                'example':{
                    'success':False,
                    'error': 'an unexpected error occured'
                }
            }
        }
    )
    
    def post(self, request, pk):
        
        data = request.data
        try:
            query = Accommodation.objects.get(pk=pk)
            detail_obj = AccommodationDetail.objects.filter(accommodation=query).first()
            
            detail_obj.title = data.get("title", detail_obj.title)
            detail_obj.description = data.get("description", detail_obj.description)
            detail_obj.url = data.get("url", detail_obj.url)
            detail_obj.sub_description = data.get("footer", detail_obj.sub_description)
            detail_obj.save()
            
            # Translate Content Into Specific Languages
            translating_data = {
                "title":detail_obj.title,
                "description": detail_obj.description,
                "sub_description": detail_obj.sub_description
            }
            translating_fields = [('title', 'str'), ('description', 'str'), ('sub_description', 'str')]
            translate_content.delay(translating_data, translating_fields, detail_obj._meta.model_name, detail_obj.pk)
            
            return response(
                success=True,
                message=f"{query.title} Detail Data Updated Succefully"
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
@extend_schema(tags=['Accommodation Page'])
class AccommodationDetailItemAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Accommodation Detail Item Data (User and Owner)",
        description="Fetch the details of the accommodation detail item data.",
        parameters=[
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=f"Language code for translation. Supported languages: {', '.join(VALID_LANGUAGES)}",
                examples=[
                    OpenApiExample(
                        name="English",
                        value="EN",
                        description="Retrieve data in English"
                    ),
                    OpenApiExample(
                        name="Arabic",
                        value="AR",
                        description="Retrieve data in French"
                    )
                ],
                enum = TRANSLATED_LANGUAGES
            )
        ],
        responses={
            200: {
                "example": {
                    "success": True,
                    "message": "Accommodation Detail Item Data Retrieved Successfully",
                    "data": {
                        "pk": "int",
                        "title": "string",
                        "description": "string",
                        "footer": "string",
                        "image": "Image URL"
                    }
                }
            },
            400: {
                "example": {
                    "success": False,
                    "message": "An unexpected error occurred."
                }
            }
        },
    )
    
    def get(self, request, pk):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query = AccommodationDetailItem.objects.get(id=pk)
            
            first_id = AccommodationDetailItem.objects.filter(accommodation_detail=query.accommodation_detail).aggregate(first_id=Min('id'))['first_id']
            
            res_data = {
                "pk": query.pk,
                "title": query.title,
                "description": query.description,
                "footer": query.sub_description,
                "image": query.image.url if query.image else None,
                "isFooter": query.pk == first_id  
            }
            return response(
                success=True,
                message=f"{query.accommodation_detail.accommodation.title} Item Data Retrieved Succesfully",
                data=res_data
            )
        except AccommodationDetailItem.DoesNotExist:
            return response(
                success=False,
                message="Detail Item Object Does Not Exist"
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
            
    @extend_schema(
        summary="Update Accommodation Detail Item Data (Owner)",
        description="Update the details of the accommodation detail item data.",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type":"object", "description": 'Send the data like this: ["obj1", "obj2", "obj3", "obj4"]'},
                    "footer": {"type":"object", "description": 'Send the data like this: ["obj1", "obj2", "obj3", "obj4"]'},
                    "image":{"type":"string","format":"binary"}
                }
            }
        },
        responses={
            200:{
                'example':{
                    'success':True,
                    'message':'Accommodation Detail Item Data Updated Successfully',
                    'data':[]
                }
            },
            400:{
                'example':{
                    'success':False,
                    'error': 'an unexpected error occured'
                }
            }
        }
    )
            
    def post(self, request, pk):
        
        data = request.data
        try:
            query = AccommodationDetailItem.objects.get(id=pk)
            
            query.title = data.get('title', query.title)
            query.description = json.loads(data.get('description', query.description))
            query.sub_description = json.loads(data.get('footer', query.sub_description)) if data.get('footer') else query.sub_description
            image_file = data.get('image', None)
            query.image = image_file if hasattr(image_file, 'read') else query.image
            query.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":query.title,
                "description": query.description
            }
            translating_fields = [('title', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            res_data = {
                "pk":query.pk,
                "title":query.title,
                "description":query.description,
                "footer":query.sub_description,
                "image":query.image.url if query.image else None
            }
            return response(
                success=True,
                message=f"{query.accommodation_detail.accommodation.title} Item Data Updated Succesfully",
                data=res_data
            )
        except AccommodationDetailItem.DoesNotExist:
            return response(
                success=False,
                message="Detail Item Object Does Not Exist"
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

@extend_schema(tags=['Accommodation Page'])          
class AccommodationDetailFooterAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Other Villas Details",
        description="Fetch a list of accommodations excluding the current accommodation specified by the `pk` parameter.",
        parameters=[
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=f"Language code for translation. Supported languages: {', '.join(VALID_LANGUAGES)}",
                examples=[
                    OpenApiExample(
                        name="English",
                        value="EN",
                        description="Retrieve data in English"
                    ),
                    OpenApiExample(
                        name="Arabic",
                        value="AR",
                        description="Retrieve data in French"
                    )
                ],
                enum = TRANSLATED_LANGUAGES
            )
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="List of other accommodations retrieved successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Accommodation Data Found",
                            "data": [
                                {
                                    "id": 1,
                                    "title": "Luxury Beach Villa",
                                    "image": "https://example.com/image1.jpg"
                                },
                                {
                                    "id": 2,
                                    "title": "Oceanfront Suite",
                                    "image": "https://example.com/image2.jpg"
                                }
                            ]
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Unexpected error occurred.",
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "An error occurred: [Error Details]"
                        }
                    )
                ]
            )
        }
    )
    def get(self, request, pk):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query = Accommodation.objects.exclude(pk=pk)
            return response(
                success=True,
                message="Accommodation Data Found",
                data=[
                    {
                        "id": obj.pk,
                        "title": obj.title,
                        "image": obj.image.url if obj.image else None
                    }
                    for obj in query
                ]
            )
        except Exception as e:
            return response(
                success=False,
                message=f"An error occurred: {str(e)}"
            )


"""Accommodation Page Functions End Here"""

"""User Review Page Functions Start Here"""
@extend_schema(tags=["User Review page"])
class UserReviewsListAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Fetch user reviews List",
        description="Fetch all user review List",
        responses={
            200: OpenApiResponse(
                response=UserReviewSerializer(many=True),
                description="User Reviews Listed Successfully",
                examples=[
                    OpenApiExample(
                        name="example-1",
                        value={
                            "success": True,
                            "message": "User Reviews Listed Successfully",
                            "data": [
                                {
                                    "id": 1,
                                    "name": "str",
                                    "designation": "str",
                                    "description": "str",
                                    "rating": "int",
                                    "created_at": "date-time"
                                },
                                {
                                    "id": 2,
                                    "name": "str",
                                    "designation": "str",
                                    "description": "str",
                                    "rating": "int",
                                    "created_at": "date-time"
                                }
                            ]
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=empty,
                description="An unexpected error occurred.",
                examples=[
                    OpenApiExample(
                        name="example-400",
                        value={
                            "success": False,
                            "error": "str"
                        },
                        status_codes=["400"]
                    )
                ]
            )
        },
        methods=['GET']
    )
    def get(self, request, *args, **kwargs):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query = UserReview.objects.all().order_by('-created_at')
            res_data = UserReviewSerializer(query, many=True).data
            
            return response(
                success=True,
                message="User Reviews Listed Successfully",
                data=res_data
            )
        except Exception as e:
            return response(
                success=False,
                error=str(e),
                status=400
            )
            
    @extend_schema(
        summary="Create User Review",
        description="Create a new user review",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "example": "John Doe"},
                    "designation": {"type": "string", "example": "Software Engineer"},
                    "description": {"type": "string", "example": "Excellent service!"},
                    "rating": {"type": "integer", "example": 5, "description": "Rating given by the user (1-5)."},
                    "image": {"type": "string", "format": "binary", "description": "Upload an image file."},
                },
                "required": ["name", "designation", "description", "rating", "image"],
            }
        },
        responses={
            200: OpenApiResponse(
                response=UserReviewSerializer,
                description="User Review Created Successfully",
                examples=[
                    OpenApiExample(
                        name="example-1",
                        value={
                            "success": True,
                            "message": "User Review Created Successfully",
                            "data": {
                                "id": 1,
                                "name": "str",
                                "designation": "str",
                                "description": "str",
                                "rating": "int",
                                "created_at": "date-time"
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=empty,
                description="Failed to Create User Review",
                examples=[
                    OpenApiExample(
                        name="example-400",
                        value={
                            "success": False,
                            "error": "str"
                        },
                        status_codes=["400"]
                    )
                ]
            )
        },
        methods=['POST']
    )

    def post(self, request, *args, **kwargs):
        
        data = request.data
        serializer = UserReviewSerializer(data=data)
        
        if serializer.is_valid():
            serializer.save()
            query = UserReview.objects.get(id=serializer.data.get('id'))
            
            #Translate Content Into Specific Languages
            translating_data = {
                "name":query.name,
                "designation": query.designation,
                "description": query.description
            }
            translating_fields = [('name', 'str'), ('designation', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            return response(
                success=True,
                message="User Review Created Succefully",
                data=serializer.data
            )
            
        return response(
            success=False,
            message="Failed to Create User Review",
            data=serializer.errors
        )

@extend_schema(tags=["User Review page"])
class UserReviewAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve User Review",
        description="Fetch the details of a specific user review by its ID.",
        parameters=[
            OpenApiParameter(name="id",required=True,type=int, location='path')
        ],
        responses={
            200: OpenApiResponse(
                description="User Review Retrieved Successfully",
                response=UserReviewSerializer,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Data Retrieved Successfully",
                            "data": {
                                "id": 1,
                                "name": "str",
                                "designation": "str",
                                "description": "str",
                                "rating": "int",
                                "image":"Image Url"
                            },
                        },
                    )
                ],
            ),
            400: OpenApiResponse(
                response=empty,
                description="User Review Not Found",
                examples=[
                    OpenApiExample(
                        name="Not Found Example",
                        value={
                            "success": False,
                            "error": "str",
                        },
                        response_only = True
                    )
                ],
            ),
        },
        methods=['GET']
    )
    
    def get(self, request, pk):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query = UserReview.objects.get(id=pk)
            
            return response(
                success=True,
                message="Data Retrieved Succesfully",
                data=UserReviewSerializer(query).data
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e),
            )
            
    @extend_schema(
        summary="Update User Review",
        description="Update a specific user review by providing new details.",
        parameters=[OpenApiParameter(name="id", type=int, required=True, location='path',description="Primary key of the User Review to be updated.")],
        request={
            "multipart/form-data": {
                "type":"object",
                "properties": {
                    "name": {"type":"string", "example": "John Doe"},
                    "designation": {"type": "string", "example": "Software Engineer",},
                    "description": {"type": "string", "example": "Excellent service!"},
                    "rating": {"type": "integer", "example": 5, "description": "Rating given by the user (1-5)."},
                    "image": {"type": "string", "format": "binary", "description": "Upload an image file."},
                },
                "required": ["name", "designation", "description", "rating", "image"]
            }
        },
        responses={
            200: OpenApiResponse(
                response=empty,
                description="User Review updated successfully.",
                examples=[
                    OpenApiExample(
                        name="Example-1",
                        value={
                            "success": True,
                            "message": "User Review Updated Successfully",
                            "data": {
                                "id": 1,
                                "name": "John Doe",
                                "designation": "Software Engineer",
                                "description": "Excellent service!",
                                "rating": 5,
                                "image": "uploaded_file_path.jpg"
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=empty,
                description="Unexpected error occurred.",
                examples=[
                    OpenApiExample(
                        name="example-1",
                        value={
                            "success": False,
                            "message": "Failed to Update User Review",
                            "data": {"rating": ["This field is required."]}
                        }
                    ),
                    OpenApiExample(
                        name="example-2",
                        value={
                            "success": False,
                            "error": "Internal server error."
                        }
                    )
                ]
            )
        }
    )
            
    def post(self, request, pk):
        
        data = request.data
        try:
            query = UserReview.objects.get(id=pk)
            
            serializer = UserReviewSerializer(data=data, instance=query)
            if serializer.is_valid():
                serializer.save()
                
                query = UserReview.objects.get(serializer.validated_data['id'])
            
                #Translate Content Into Specific Languages
                translating_data = {
                    "name":query.name,
                    "designation": query.designation,
                    "description": query.description
                }
                translating_fields = [('name', 'str'), ('designation', 'str'), ('description', 'str')]
                translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
                
                return response(
                    success=True,
                    message="User Review Updated Succefully",
                    data=serializer.data
                )
            
            return response(
                success=False,
                message="Failed to Update User Review",
                data=serializer.errors
            )
        
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
    
    @extend_schema(
        summary="Delete User Review",
        description="Delete a specific user review by its ID.",
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="User Review deleted successfully.",
                examples=[
                    OpenApiExample(
                        name="Example-1",
                        value={
                            "success": True,
                            "message": "User Review Deleted Successfully"
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Unexpected error occurred.",
                examples=[
                    OpenApiExample(
                        name="Example-1",
                        value={
                            "success": False,
                            "error": "Internal server error."
                        }
                    )
                ]
            )
        }
    )
            
    def delete(self, request, pk):
        try:
            query = UserReview.objects.get(id=pk)
            query.delete()
            
            return response(
                success=True,
                message="User Review Deleted Succefully"
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

"""User Review Page Functions End Here"""

"""Splash Screen Page Functions Start Here"""
@extend_schema(tags=['Splash Screen'])
class SplashScreensListAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    def splash_screen_response(self, query):
        res_data = {
                "id":query.pk,
                "title_one":query.title_one,
                "title_two":query.title_two,
                "title_three":query.title_three,
                "title_four":query.title_four,
                "description":query.description,
                "images":[
                    {
                        "id":obj.pk,
                        "order":obj.order,
                        "image":obj.image.url if obj.image else None
                    }
                    for obj in query.ss_images.all().order_by('order')
                ]
            }
        return res_data
    
    @extend_schema(
        summary="Retrieve All Splash Screens (Owner and User)",
        description=(
            "Fetches all splash screens for the owner, including their associated gallery images. "
            "Each splash screen contains details such as name, sub-name, description, navbar, footer, "
            "and a list of gallery images. Active splash screens are prioritized."
        ),
        parameters=[
            OpenApiParameter(
                name='view',
                type=OpenApiTypes.STR,
                required=True,
                location=OpenApiParameter.QUERY,
                description="View a Single Active Splash Screen Send view=user or List all of them send view=owner",
                enum=['user', 'owner']
            )
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Splash screens retrieved successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example - Single Splash Screen",
                        value={
                            "success": True,
                            "message": "Splash screens retrieved successfully.",
                            "data": [
                                {
                                    "id": 1,
                                    "title":"string",
                                    "is_active": True,
                                    "description": "string",
                                    "gallery_images": [
                                        {
                                            "order": 1,
                                            "image": "https://example.com/images/image1.jpg"
                                        },
                                        {
                                            "order": 2,
                                            "image": "https://example.com/images/image2.jpg"
                                        }
                                    ]
                                }
                            ]
                        }
                    ),
                    OpenApiExample(
                        name="Success Example - Multiple Splash Screen",
                        value={
                            "success": True,
                            "message": "Splash screens retrieved successfully.",
                            "data": [
                                {
                                    "id": 1,
                                    "title":"string",
                                    "is_active": True,
                                },
                                {
                                    "id": 2,
                                    "title":"string",
                                    "is_active": True,
                                },
                                {
                                    "id": 3,
                                    "title":"string",
                                    "is_active": True,
                                },
                            ]
                        }
                    ),
                    OpenApiExample(
                        name="Success Example - No Data",
                        value={
                            "success": True,
                            "message": "No splash screens found.",
                            "data": []
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Invalid request or validation error.",
                examples=[
                    OpenApiExample(
                        name="Error Example - Unexpected Error",
                        value={
                            "success": False,
                            "error": "An unexpected error occurred. Please try again later."
                        }
                    )
                ]
            )
        }
    )

    def get(self, request, *args, **kwargs):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        view_params = required_field(request.query_params, 'view', 'View Parameter')
        if not view_params.lower() in ['user', 'owner']:
            return response(
                success=False,
                message="View Params Must be user or owner"
            )
        try:
            query = SplashScreen.objects.all().order_by('created_at')
            res_data = [
                {
                    "id":obj.pk,
                    "title":obj.title_one,
                    "is_active":obj.is_active,
                }
                for obj in query
            ]
            if view_params == 'user':
                query = query.filter(is_active=True).first()
                res_data = self.splash_screen_response(query)
            return response(
                success=True,
                message="Splash screens retrieved successfully.",
                data=res_data
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

    @extend_schema(
        summary="Create a New Splash Screen with Images",
        description=(
            "Creates a new splash screen and associates it with a set of uploaded images. "
            "The splash screen includes multiple title fields, a description, and is initially set to inactive. "
            "Each image is provided as a file in the request body, with keys `image_1`, `image_2`, etc., up to `image_count`."
        ),
        request={
            "multipart/form-data":{
                "type": "object",
                "properties": {
                    "title_one": {
                        "type": "string",
                        "description": "The primary title of the splash screen.",
                    },
                    "title_two": {
                        "type": "string",
                        "description": "The secondary title of the splash screen",
                    },
                    "title_three": {
                        "type": "string",
                        "description": "The tertiary title of the splash screen",
                    },
                    "title_four": {
                        "type": "string",
                        "description": "The fourth title of the splash screen",
                    },
                    "description": {
                        "type": "object",
                        "description": "A description of the splash screen in json format.",
                    },
                    "image_count": {
                        "type": "integer",
                        "description": "The number of images being uploaded.",
                    },
                    "image_1": {
                        "type": "string",
                        "format": "binary",
                        "description": "The first image file to associate with the splash screen.",
                    },
                    "image_2": {
                        "type": "string",
                        "format": "binary",
                        "description": "The second image file (if applicable).",
                    },
                    "...": {
                        "type": "string",
                        "format": "binary",
                        "description": "Additional images based on `image_count`."
                    },
                },
            },
            "required": ["title_one", "description", "image_count"]
        },
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Splash screen created successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Splash screen created successfully."
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Invalid request or missing required fields.",
                examples=[
                    OpenApiExample(
                        name="Error Example - Missing Required Fields",
                        value={
                            "success": False,
                            "message": "The field 'image_count' is required."
                        }
                    ),
                    OpenApiExample(
                        name="Error Example - Invalid Image File",
                        value={
                            "success": False,
                            "message": "Invalid image file provided for 'image_3'."
                        }
                    )
                ]
            ),
            500: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Server error occurred while creating the splash screen.",
                examples=[
                    OpenApiExample(
                        name="Error Example - Server Error",
                        value={
                            "success": False,
                            "message": "An unexpected error occurred. Please try again later."
                        }
                    )
                ]
            )
        }
    )

    def post(self, request, *args, **kwargs):
        data = request.data

        image_count = required_field(data, 'image_count', 'Image Count')
        try:
            ss_obj = SplashScreen.objects.create(
                title_one = data.get('title_one'),
                title_two = data.get('title_two'),
                title_three = data.get('title_three'),
                title_four = data.get('title_four'),
                description = json.loads(data.get('description')),
                is_active = False
            )
            for num in range(1, int(image_count) + 1):
                image_file = data.get(f"image_{num}")
                if image_file and hasattr(image_file, 'read'):
                    obj, created = SplashScreenImage.objects.get_or_create(ss=ss_obj, order=num)
                    obj.image = image_file
                    obj.save()
                    
            #Translate Content Into Specific Languages
            translating_data = {
                "title_one":ss_obj.title_one,
                "title_two": ss_obj.title_two,
                "title_three": ss_obj.title_three,
                "title_four": ss_obj.title_four,
                "description": ss_obj.description
            }
            translating_fields = [('title_one', 'str'), ('title_two', 'str'), ('title_three', 'str'), ('title_four', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, ss_obj._meta.model_name, ss_obj.pk)

            return response(
                success=True,
                message="Splash screen created successfully."
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
            
    @extend_schema(
        summary="Activate Splash Screen",
        description="Activate a Splash Screen object by setting the `is_active` field to `True` for the specified Splash Screen and deactivating all others.",
        parameters=[
            OpenApiParameter(
                name="activate",
                description="Primary key of the Splash Screen to activate.",
                required=True,
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY
            )
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Splash Screen activated successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Response",
                        value={
                            "success": True,
                            "message": "Title One Activated Successfully"
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="An error occurred during activation.",
                examples=[
                    OpenApiExample(
                        name="Error Response",
                        value={
                            "success": False,
                            "message": "activate params must be one of the [1, 2, 3]"
                        }
                    )
                ]
            )
        }
    )
            
    def put(self, request, *args, **kwargs):
        
        try:
            ids = SplashScreen.objects.values_list('pk', flat=True).distinct()
            param = request.query_params.get('activate', None)
            if not param and param not in ids:
                return response(
                    success=False,
                    message=f"activate params must be one of the {ids}"
                )
            SplashScreen.objects.exclude(pk=int(param)).update(is_active=False)
            ss_obj = SplashScreen.objects.get(pk=int(param))
            ss_obj.is_active = False if ss_obj.is_active else True
            ss_obj.save()
            
            return response(
                success=True,
                message=f"{ss_obj.title_one} {'Activated' if ss_obj.is_active else 'Deactivated'} Succesfully"
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

@extend_schema(tags=['Splash Screen'])        
class SplashScreenAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Splash Screen Details",
        description="Fetch the details of a Splash Screen object, including associated images.",
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Splash Screen details retrieved successfully.",
                examples=[
                    OpenApiExample(
                        name="SuccessResponse",
                        value={
                            "success": True,
                            "message": "Splash Screen Retrieved Successfully",
                            "data": {
                                "id": 1,
                                "title_one": "string",
                                "title_two": "string",
                                "title_three": "string",
                                "title_four": "string",
                                "description": "string",
                                "images": [
                                    {
                                        "id": "integer",
                                        "order": "integer",
                                        "image": "Image URL"
                                    },
                                    {
                                        "id": "integer",
                                        "order": "integer",
                                        "image": "Image URL"
                                    }
                                ]
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Error occurred while fetching the Splash Screen.",
                examples=[
                    OpenApiExample(
                        name="ErrorResponse",
                        value={
                            "success": False,
                            "message": "An unexpected error occurred."
                        }
                    )
                ]
            )
        }
    )
    
    def get(self, request, pk):
        
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query = SplashScreen.objects.get(id=pk)
            res_data = {
                "id":query.pk,
                "title_one":query.title_one,
                "title_two":query.title_two,
                "title_three":query.title_three,
                "title_four":query.title_four,
                "description":query.description,
                "images":[
                    {
                        "id":obj.pk,
                        "order":obj.order,
                        "image":obj.image.url if obj.image else None
                    }
                    for obj in query.ss_images.all().order_by('order')
                ]
            }
            
            return response(
                success=True,
                message="Splash Screen Retrieved Succesfully",
                data=res_data
            )
            
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

    @extend_schema(
        summary="Update Splash Screen Details",
        description="Update the details of a Splash Screen object, including associated images.",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title_one": {"type": "string", "description": "The first title of the splash screen."},
                    "title_two": {"type": "string", "description": "The second title of the splash screen."},
                    "title_three": {"type": "string", "description": "The third title of the splash screen."},
                    "title_four": {"type": "string", "description": "The fourth title of the splash screen."},
                    "description": {"type": "string", "description": "JSON string representing the description."},
                    "image_count": {"type": "integer", "description": "The number of images to upload."},
                    "image_1": {"type": "string", "format": "binary", "description": "The first image file."},
                    "image_2": {"type": "string", "format": "binary", "description": "The second image file (if applicable)."}
                    # Add more `image_*` fields as needed
                },
                "required": ["image_count"]
            }
        },
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Splash Screen updated successfully.",
                examples=[
                    OpenApiExample(
                        name="Success Response",
                        value={
                            "success": True,
                            "message": "Splash Screen Updated Successfully"
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="An error occurred while updating the Splash Screen.",
                examples=[
                    OpenApiExample(
                        name="Error Response",
                        value={
                            "success": False,
                            "message": "An unexpected error occurred."
                        }
                    )
                ]
            )
        }
    )


    def post(self, request, pk):
        data = request.data
        image_count = required_field(data, 'image_count', 'Image Count')
        try:
            query = SplashScreen.objects.get(id=pk)
            
            query.title_one = data.get('title_one', query.title_one)
            query.title_two = data.get('title_two', query.title_two)
            query.title_three = data.get('title_three', query.title_three)
            query.title_four = data.get('title_four', query.title_four)
            query.description = json.loads(data.get('description', query.description))
            
            for num in range(1, int(image_count)+1):
                image_file = data.get(f"image_{num}")
                if image_file and hasattr(image_file, 'read'):
                    obj, created = SplashScreenImage.objects.get_or_create(ss=query, order=num)
                    obj.image = image_file
                    obj.save()
            query.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title_one":query.title_one,
                "title_two": query.title_two,
                "title_three": query.title_three,
                "title_four": query.title_four,
                "description": query.description
            }
            translating_fields = [('title_one', 'str'), ('title_two', 'str'), ('title_three', 'str'), ('title_four', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)

            return response(
                success=True,
                message="Splash Screen Updated Successfully"
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

"""Splash Screen Page Functions End Here"""

"""Gallery Page Functions Start Here"""

@extend_schema(tags=['Gallery'])
class GalleryAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Gallery Data",
        description="Fetch details of the gallery, including title, description, and images(thumbnails).",
        responses={
            200: OpenApiResponse(
                description="Gallery data retrieved successfully.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Response",
                        value={
                            "success": True,
                            "message": "string",
                            "data": {
                                "navbar": "string",
                                "navbar_code": "string",
                                "title": "string",
                                "description": "string",
                                "images": [
                                    {
                                        "order": "integer",
                                        "image": "string"
                                    },
                                    {
                                        "order": "integer",
                                        "image": "string"
                                    }
                                ]
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                description="An error occurred while retrieving the gallery data.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Error Response",
                        value={
                            "success": False,
                            "message": "string"
                        }
                    )
                ]
            )
        }
    )
    
    def get(self, request, *args, **kwargs):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query, created = PageGallery.objects.get_or_create(navbar='G')
                
            res_data = {
                "navbar":query.get_navbar_display(),
                "navbar_code":query.navbar,
                "title":query.title,
                "description":query.description,
                "images":[
                    {
                        "order":obj.order,
                        "image":obj.image.url if obj.image else None
                    }
                    for obj in query.gallery_images.all().order_by('order')
                ]
            }
            return response(
                success=True,
                message="Gallery Data Retrieved Succesfully",
                data=res_data
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
    
    @extend_schema(
        summary="Update Gallery Data",
        description="Update the gallery details including its title, description, and associated images.",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title of the gallery."},
                    "description": {"type": "string", "description": "Description of the gallery."},
                    "image_count": {"type": "integer", "description": "Number of images being uploaded."},
                    "image_1": {"type": "string", "format": "binary", "description": "Image file 1."},
                    "image_2": {"type": "string", "format": "binary", "description": "Image file 2."},
                    "image_n": {"type": "string", "format": "binary", "description": "Image file n."}
                }
            }
        },
        responses={
            200: OpenApiResponse(
                description="Gallery data updated successfully.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Response",
                        value={
                            "success": True,
                            "message": "Gallery Data Updated Successfully",
                            "data": {
                                "navbar": "string",
                                "navbar_code": "string",
                                "title": "string",
                                "description": "string",
                                "images": [
                                    {
                                        "order": "integer",
                                        "image": "string"
                                    },
                                    {
                                        "order": "integer",
                                        "image": "string"
                                    }
                                ]
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                description="An error occurred while updating the gallery data.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Error Response",
                        value={
                            "success": False,
                            "message": "string"
                        }
                    )
                ]
            )
        }
    )
            
    def post(self, request, *args, **kwargs):
        
        data = request.data
        image_count = required_field(data, 'image_count', 'Image')
        try:
            query, created = PageGallery.objects.get_or_create(navbar='G')
            
            query.title = data.get('title', query.title)
            query.description = data.get('description', query.description)
            
            for num in range(1, int(image_count)+1):
                image_file = data.get(f'image_{num}')
                image_obj, created = PageGalleryImage.objects.get_or_create(gallery=query, order=num)
                image_obj.image = image_file if hasattr(image_file, 'read') else image_obj.image if not created else None
                image_obj.save()
            
            query.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":query.title,
                "description": query.description
            }
            translating_fields = [('title', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            res_data = {
                "navbar":query.get_navbar_display(),
                "navbar_code":query.navbar,
                "title":query.title,
                "description":query.description,
                "images":[
                    {
                        "order":obj.order,
                        "image":obj.image.url if obj.image else None
                    }
                    for obj in query.gallery_images.all().order_by('order')
                ]
            }
            return response(
                success=True,
                message="Gallery Data Retrieved Succesfully",
                data=res_data
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

@extend_schema(tags=['Gallery'])           
class GalleryPhotosAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Gallery Photos Data",
        description="Fetch the gallery photos, including its navbar information, title, and associated images.",
        responses={
            200: OpenApiResponse(
                description="Gallery photos data retrieved successfully.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Response",
                        value={
                            "success": True,
                            "message": "Gallery Photos Data Retrieved Successfully",
                            "data": {
                                "navbar": "string",
                                "navbar_code": "string",
                                "title": "string",
                                "images": [
                                    {
                                        "id": "integer",
                                        "image": "string"
                                    },
                                    {
                                        "id": "integer",
                                        "image": "string"
                                    }
                                ]
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                description="An error occurred while retrieving the gallery photos data.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Error Response",
                        value={
                            "success": False,
                            "message": "string"
                        }
                    )
                ]
            )
        }
    )
    
    def get(self, request, *args, **kwargs):
        
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        try:
            query, created = PageGallery.objects.get_or_create(navbar='P')
            
            res_data = {
                "navbar":query.get_navbar_display(),
                "navbar_code":query.navbar,
                "title":query.title,
                "images":[
                    {
                        "id":obj.pk,
                        "image":obj.image.url if obj.image else None
                    }
                    for obj in query.gallery_images.all().order_by('created_at')
                ]
            }
            return response(
                success=True,
                message="Gallery Photos Data Retrieved Succesfully",
                data=res_data
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
            
    @extend_schema(
        summary="Update Gallery Photos Data",
        description="Update the gallery photos by adding new images and updating the gallery's title.",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Title of the gallery"
                    },
                    "images": {
                        "type": "array",
                        "items": {
                            "type": "string",
                            "format": "binary",
                            "description": "Array of image files to be uploaded"
                        },
                        "description": "List of images to add to the gallery"
                    }
                }
            }
        },
        responses={
            200: OpenApiResponse(
                description="Gallery photos data updated successfully.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Response",
                        value={
                            "success": True,
                            "message": "Gallery Photos Data Updated Successfully"
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                description="An error occurred while updating the gallery photos data.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Error Response",
                        value={
                            "success": False,
                            "message": "string"
                        }
                    )
                ]
            )
        }
    )
            
    def post(self, request, *args, **kwargs):
        data = request.data
        try:
            query, created = PageGallery.objects.get_or_create(navbar='P')
            query.title = data.get('title', query.title)
            images = data.getlist('images')
            if images:
                for image in images:
                    if hasattr(image, 'read'):
                        PageGalleryImage.objects.create(
                            gallery = query,
                            image = image,
                            order = None
                        )
            query.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":query.title
            }
            translating_fields = [('title', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            
            return response(
                success=True,
                message="Gallery Photos Data Updated Succesfully"
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
            
    @extend_schema(
        summary="Delete a Gallery Photo",
        description="Delete a specific photo from the gallery based on its ID.",
        parameters=[
            OpenApiParameter(
                name="delete",
                description="ID of the photo object to be deleted",
                required=True,
                type=OpenApiTypes.INT,
            )
        ],
        responses={
            200: OpenApiResponse(
                description="Photo object deleted successfully.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Response",
                        value={
                            "success": True,
                            "message": "Photos Object Deleted Successfully"
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Invalid or missing `delete` parameter.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Error Response",
                        value={
                            "success": False,
                            "message": "Delete Param must be a existing object ID"
                        }
                    ),
                    OpenApiExample(
                        name="Not Found Response",
                        value={
                            "success": False,
                            "message": "string"
                        }
                    )
                ]
            )
        }
    )
            
    def delete(self, request, *args, **kwargs):
        
        param = request.query_params.get('delete', None)
        if not int(param):
            return response(
                success=False,
                message="Delete Param must be a existing object ID"
            )
        
        try:
            query, created = PageGallery.objects.get_or_create(navbar='P')
            obj = PageGalleryImage.objects.get(id=int(param), gallery = query)
            obj.delete()
            return response(
                success=True,
                message="Image Deleted"
            )
            
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
            

@extend_schema(tags=['Gallery'])  
class GalleryVideosAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Gallery Videos Data",
        description="Fetch details of the gallery for videos, including  video items with their IDs, titles, and URLs.",
        responses={
            200: OpenApiResponse(
                description="Gallery videos data retrieved successfully.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Response",
                        value={
                            "success": True,
                            "message": "Gallery Videos Data Retrieved Successfully",
                            "data": {
                                "navbar": "string",
                                "navbar_code": "string",
                                "items": [
                                    {
                                        "id": 1,
                                        "title": "string",
                                        "url": "string"
                                    },
                                    {
                                        "id": 2,
                                        "title": "string",
                                        "url": "string"
                                    }
                                ]
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                description="An error occurred while retrieving the gallery videos data.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Error Response",
                        value={
                            "success": False,
                            "message": "string"
                        }
                    )
                ]
            )
        }
    )
    
    def get(self, request, *args, **kwargs):
        
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        try:
            query, created = PageGallery.objects.get_or_create(navbar='V')
            
            res_data = {
                "navbar":query.get_navbar_display(),
                "navbar_code":query.navbar,
                # "title":query.title,
                "items":[
                    {
                        "id":obj.pk,
                        "title":obj.title,
                        "url":obj.url
                    }
                    for obj in query.gallery_images.all().order_by('created_at')
                ]
            }
            return response(
                success=True,
                message="Gallery Videos Data Retrieved Succesfully",
                data=res_data
            )
            
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
    

    @extend_schema(
        summary="Add Gallery Videos Data",
        description="Add video items to the gallery, including their titles and URLs.",
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "items": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "title": {"type": "string", "description": "The title of the video."},
                                "url": {"type": "string", "description": "The URL of the video."}
                            },
                            "required": ["title", "url"]
                        }
                    }
                },
                "required": ["items"]
            }
        },
        responses={
            200: OpenApiResponse(
                description="Videos added successfully.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Response",
                        value={
                            "success": True,
                            "message": "2 Videos Added Successfully"
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                description="An error occurred while adding the videos.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Error Response",
                        value={
                            "success": False,
                            "message": "string"
                        }
                    )
                ]
            )
        }
    )
            
    def post(self, request, *args, **kwargs):
        
        try:
            query, created = PageGallery.objects.get_or_create(navbar='V')
            
            items = request.data.get('items', None)
            if items:
                for item in items:
                    query = PageGalleryImage.objects.create(
                        gallery = query,
                        title = item.get('title'),
                        url = item.get('url')
                    )
                    #Translate Content Into Specific Languages
                    translating_data = {
                        "title":query.title
                    }
                    translating_fields = [('title', 'str')]
                    translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
            return response(
                success=True,
                message=f"{len(items)} Videos Added Succesfully"
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

    @extend_schema(
        summary="Delete a Gallery Video",
        description="Delete a specific Video from the gallery based on its ID.",
        parameters=[
            OpenApiParameter(
                name="delete",
                description="ID of the Video object to be deleted",
                required=True,
                type=OpenApiTypes.INT,
            )
        ],
        responses={
            200: OpenApiResponse(
                description="Video object deleted successfully.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Response",
                        value={
                            "success": True,
                            "message": "Video Object Deleted Successfully"
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Invalid or missing `delete` parameter.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Error Response",
                        value={
                            "success": False,
                            "message": "Delete Param must be a existing object ID"
                        }
                    ),
                    OpenApiExample(
                        name="Not Found Response",
                        value={
                            "success": False,
                            "message": "string"
                        }
                    )
                ]
            )
        }
    )

    def delete(self, request, *args, **kwargs):
        
        param = request.query_params.get('delete', None)
        if not int(param):
            return response(
                success=False,
                message="Delete Param must be a existing object ID"
            )
        
        try:
            query, created = PageGallery.objects.get_or_create(navbar='V')
            obj = PageGalleryImage.objects.get(id=int(param), gallery = query)
            obj.delete()
            return response(
                success=True,
                message="Video Object Deleted Succcesfully"
            )
            
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

"""Gallery Page Functions End Here"""


"""Contact Us Page Function Start Here"""

@extend_schema(tags=['Contact Us Page'])
class ContactUsAPIView(APIView):
    # permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="List all Enquiries (Owner)",
        description="Fetch all enquiries submitted by users.",
        responses={
            200: OpenApiResponse(
                description="View Full Response",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Data Retrieved Successfully",
                            "data": [
                                {
                                    "id": "integer",
                                    "name": "string",
                                    "email": "string",
                                    "phone": "string",
                                    "message": "string",
                                    "created_at": "string (ISO 8601 format)"
                                }
                            ]
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                description="An error occurred while retrieving the data.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Error Response",
                        value={
                            "success": False,
                            "message": "string"
                        }
                    )
                ]
            )
        }
    )
    
    def get(self, request, *args, **kwargs):
        
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        try:
            query = ContactUs.objects.all().order_by('-created_at')
            serializer = ContactUsSerializer(query, many=True)
            return response(
                success=True,
                message="Data Retrieved Succesfully",
                data=serializer.data
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
            
    @extend_schema(
        summary="Create New Enquiry (User)",
        description="Submit a new enquiry to the system.",
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Name of the user."},
                    "email": {"type": "string", "format": "email", "description": "User's email address."},
                    "phone": {"type": "string", "description": "User's contact number."},
                    "message": {"type": "string", "description": "Message or enquiry details."}
                },
                "required": ["name", "email", "message"]
            }
        },
        responses={
            200: OpenApiResponse(
                description="View Full Response",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Request Submitted Successfully",
                            "data": {
                                "id": "integer",
                                "name": "string",
                                "email": "string",
                                "phone": "string",
                                "message": "string",
                                "created_at": "string (ISO 8601 format)"
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Failed to Create Request",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Error Example",
                        value={
                            "success": False,
                            "message": "string",
                            "data": {
                                "name": ["This field is required."],
                                "email": ["Enter a valid email address."]
                            }
                        }
                    )
                ]
            )
        }
    )
            
    def post(self, request, *args, **kwargs):
        
        data = request.data
        
        try:
            serializer = ContactUsSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                return response(
                    success=True,
                    message="Request Submitted Succesfully",
                    data=serializer.data
                )
            return response(
                    success=True,
                    message="Failed to Create Request",
                    data=serializer.errors
                )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )
            
    @extend_schema(
        summary="Update or Delete Enquiry (Owner)",
        description="Update the status of an enquiry or delete it. Use the 'id' query parameter to specify the enquiry and 'change' to define the action: 'C' (Closed), 'R' (Responded), or 'D' (Delete).",
        parameters=[
            OpenApiParameter(
                name="id",
                type=OpenApiTypes.INT,
                description="ID of the enquiry to be updated or deleted.",
                required=True
            ),
            OpenApiParameter(
                name="change",
                type=OpenApiTypes.STR,
                enum=["C", "R", "D"],
                description="Action to perform: 'C' (Closed), 'R' (Responded), 'D' (Delete).",
                required=True
            )
        ],
        responses={
            200: OpenApiResponse(
                description="Operation Successful",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example - Status Updated",
                        value={
                            "success": True,
                            "message": "Status Updated Successfully",
                            "data": {
                                "id": "integer",
                                "name": "string",
                                "email": "string",
                                "phone": "string",
                                "message": "string",
                                "status": "string",
                                "created_at": "string (ISO 8601 format)"
                            }
                        }
                    ),
                    OpenApiExample(
                        name="Success Example - Object Deleted",
                        value={
                            "success": True,
                            "message": "Object Deleted"
                        }
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Invalid Input",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Error Example - Missing or Invalid Parameters",
                        value={
                            "success": False,
                            "message": "Change param must be [C(Closed), R(Responded)]"
                        }
                    )
                ]
            )
        }
    )

    def put(self, request, *args, **kwargs):
        
        id = required_field(request.query_params, 'id', 'ID')
        change_param = request.query_params.get('change', None)
        if not change_param or change_param.upper() not in ['C', 'R', 'D']:
            return response(
                success=False,
                message="Change param must be [C(Closed), R(Responded)]"
            )
            
        try:
            query = ContactUs.objects.get(pk=id)
            if change_param.upper() == 'D':
                query.delete()
                return response(
                    success=True,
                    message="Object Deleted"
                )
            query.status = change_param.upper()
            query.save()
            serializer = ContactUsSerializer(query)
            return response(
                success=True,
                message="Status Updated Succesfully",
                data=serializer.data
            )
        except Exception as e:
            return response(
                success=False,
                message=str(e)
            )

"""Contact Us Page Function End Here"""

"""Speacial Event's Page Function Start Here"""
@extend_schema(tags=['Speacial Event'])
class SpeacialEventGalleryAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    def get_gallery(self):
        return PageGallery.objects.get_or_create(navbar='SP')[0]
    
    def create_sp_response(self, query):
        res_data = {
            "title":query.title,
            "footer":query.footer,
            "image":query.image.url if query.image else None
        }
        return res_data
    
    @extend_schema(
        summary="View Special Gallery Page Gallery (User and Owner)",
        description="Fetches the special event gallery details, including title, footer, and image (if available).",
        responses={
            200: OpenApiResponse(
                description="Special Gallery Page Retrieved Successfully",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Special Page Gallery Retrieved Successfully",
                            "data": {
                                "title": "string",
                                "footer": "string",
                                "image": "string (URL or None)"
                            }
                        }
                    )
                ]
            )
        }
    )
    
    def get(self, request, *args, **kwargs):
        
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        query = self.get_gallery()
        res_data = self.create_sp_response(query)
        return response(
            success=True,
            message="Speacial Page Gallery Retrieved Succesfully",
            data=res_data
        )
    
    @extend_schema(
        summary="Update Special Gallery Page Gallery (Owner)",
        description="Updates the special event gallery details, including title, footer, and image (optional).",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "footer": {"type": "string"},
                    "image": {"type": "string", "format":"binary"}
                }
            }
        },
        responses={
            200: OpenApiResponse(
                description="Special Gallery Page Updated Successfully",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Special Page Gallery Updated Successfully",
                            "data": {
                                "title": "string",
                                "footer": "string",
                                "image": "string (URL or None)"
                            }
                        }
                    )
                ]
            )
        }
    )
    
    def post(self, request, *args, **kwargs):
        
        data = request.data
        query = self.get_gallery()
        query.title = data.get('title', query.title)
        query.footer = data.get('footer', query.footer)
        query.image = data.get('image') if hasattr(data.get('image'), 'read') else query.image
        query.save()
        
        #Translate Content Into Specific Languages
        translating_data = {
            "title":query.title,
            "footer": query.footer
        }
        translating_fields = [('title', 'str'), ('footer', 'str')]
        translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
        
        res_data = self.create_sp_response(query)
        return response(
            success=True,
            message="Speacial Page Gallery Updated Succesfully",
            data=res_data
        )

@extend_schema(tags=['Speacial Event'])    
class SpeacialEventAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    def create_sp_response(self, query):
        res_data = {
            "title":query.title,
            "description":query.description,
            "items":[
                {   
                    "id":item.pk,
                    "title":item.title,
                    "description":item.description,
                    "images":[
                        {   
                            "id":obj.pk,
                            "order":obj.order,
                            "image":obj.Image.url if obj.Image else None
                        }
                        for obj in item.images.all().order_by('created_at')
                    ]
                }
                for item in query.items.all().order_by('created_at')
            ]
        }
        return res_data
    
    @extend_schema(
        summary="View Special Event Page (User and Owner)",
        description="Retrieve special event page data.",
        responses={
            200: OpenApiResponse(
                description="Special Event Page Data Retrieved Successfully",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Special Page Data Retrieved Successfully",
                            "data": {
                                "title": "string",
                                "description": "string",
                                "items": [
                                    {
                                        "id": "integer",
                                        "title": "string",
                                        "description": "string",
                                        "images": [
                                            {
                                                "id": "integer",
                                                "order": "integer",
                                                "image": "string (URL or None)"
                                            }
                                        ]
                                    }
                                ]
                            }
                        }
                    ),
                ]
            )
        }   
    )
    
    def get(self, request, *args, **kwargs):
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        query = SpeacialEvent.objects.get_or_create(title='Sample Text')[0] if not SpeacialEvent.objects.exists() else SpeacialEvent.objects.first()
        
        # Create the necessary number of 'SpecialEventItem' instances if they don't exist
        item_count = SpecialEventItem.objects.count()
        # Ensure there are exactly 5 items
        if item_count != 5:
            required_item = 5 - item_count
            for _ in range(required_item):
                SpecialEventItem.objects.create(speacial_event=query)
                
        res_data = self.create_sp_response(query)
        return response(
            success=True,
            message="Speacial Page Data Retrieved Succesfully",
            data=res_data
        )
        
    @extend_schema(
        summary="Update Special Event Page (Owner)",
        description="update the title and description of the special event.",
        responses={
            200: OpenApiResponse(
                description="Special Event Page Data Updated Successfully",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Special Page Data Updated Successfully",
                            "data": {}
                        }
                    )
                ]
            )
        },
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"}
                }
            }
        }
    )
    def post(self, request, *args, **kwargs):
        data = request.data
        query = SpeacialEvent.objects.first()
        query.title = data.get('title', query.title)
        query.description = data.get('description', query.description)
        query.save()
        
        #Translate Content Into Specific Languages
        translating_data = {
            "title":query.title,
            "description": query.description
        }
        translating_fields = [('title', 'str'), ('description', 'str')]
        translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
        
        return response(
            success=True,
            message="Speacial Page Data Updated Succesfully"
        )

@extend_schema(tags=['Speacial Event'])       
class SpeacialEventItemAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    def create_response(self, query):
        res_data = {
            "id":query.pk,
            "title":query.title,
            "description":query.description,
            "images":[
                {
                    "id":obj.pk,
                    "order":obj.order,
                    "image":obj.Image.url if obj.Image else None
                }
                for obj in query.images.all().order_by('created_at')
            ]
        }
        return res_data
    
    @extend_schema(
        summary="Retrieve Special Event Item Details (User and Owner)",
        description="Retrieve details of a specific special event item, including its images.",
        responses={
            200: OpenApiResponse(
                description="Special Event Item Retrieved Successfully",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Special Event Item Retrieved Successfully",
                            "data": {
                                "id": "integer",
                                "title": "string",
                                "description": "string",
                                "images": [
                                    {
                                        "id": "integer",
                                        "order": "integer",
                                        "image": "string (URL or None)"
                                    }
                                ]
                            }
                        }
                    )
                ]
            )
        }
    )
    
    def get(self, request, pk):
        
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        query = SpecialEventItem.objects.get(id=pk)
        res_data = self.create_response(query)
        
        return response(
            success=True,
            message="Speacial Event Item Retrieved Successfully",
            data=res_data
        )
    
    @extend_schema(
        summary="Update Special Event Item Details (Owner)",
        description="Update the title, description, and images of a specific special event item.",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "image_count": {
                        "type": "integer",
                        "description": "The number of images to be uploaded for the special event item"
                    },
                    "image_1": {"type": "string", "format": "binary"},
                    "image_2": {"type": "string", "format": "binary"},
                    "image_3": {"type": "string", "format": "binary"},
                    "image_4": {"type": "string", "format": "binary"},
                    "image_5": {"type": "string", "format": "binary"},
                    # Repeat for the maximum number of images expected
                }
            }
        },
        responses={
            200: OpenApiResponse(
                description="Special Event Item Updated Successfully",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Special Event Item Updated Successfully",
                            "data": {}
                        }
                    )
                ]
            )
        }
    )
    
    def post(self, request, pk):
        data = request.data
        image_count = required_field(data, 'image_count', 'Image Count')
        
        query = SpecialEventItem.objects.get(id=pk)
        query.title = data.get('title', query.title)
        query.description = data.get('description', query.description)
        
        for num in range(1, int(image_count)+1):
            image_file = data.get(f'image_{num}')
            obj = SpecialEventItemImage.objects.get_or_create(order=num, sp_item=query)[0]
            obj.Image = image_file if hasattr(image_file, 'read') else obj.Image
            obj.save()
        
        query.save()
        
        #Translate Content Into Specific Languages
        translating_data = {
            "title":query.title,
            "description": query.description
        }
        translating_fields = [('title', 'str'), ('description', 'str')]
        translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
        
        return response(
            success=True,
            message="Speacial Event Item Updated Successfully"
        )
        
"""Speacial Event's Page End Here"""

"""Experience Page Function Start Here"""

@extend_schema(tags=['Experience Page'])
class ExperienceGalleryAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Experience Page Gallery (User and Owner)",
        description="Fetch the experience page gallery details, including title and image.",
        responses={
            200: OpenApiResponse(
                description="Experience Page Gallery Retrieved Successfully",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Experience Page Gallery Retrieved Successfully",
                            "data": {
                                "title": "string",
                                "image": "string (URL or None)"
                            }
                        }
                    )
                ]
            )
        }
    )
    
    def get(self, request, *args, **kwargs):
        
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        query = PageGallery.objects.get_or_create(navbar='E')[0]
        res_data = {
            "title":query.title,
            "image":query.image.url if query.image else None
        }
        return response(
            success=True,
            message="Experience Page Gallery Retrieved Succesfully",
            data=res_data
        )
        
    @extend_schema(
        summary="Update Experience Page Gallery (Owner)",
        description="Update the experience page gallery details, including title and image.",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "image": {"type": "string", "format":"binary"}
                }
            }
        },
        responses={
            200: OpenApiResponse(
                description="Experience Page Gallery Updated Successfully",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Experience Page Gallery Updated Successfully",
                            "data": {
                                "title": "string",
                                "image": "string (URL or None)"
                            }
                        }
                    )
                ]
            )
        }
    )
        
    def post(self, request, *args, **kwargs):
        
        data = request.data
        query = PageGallery.objects.get_or_create(navbar='E')[0]
        query.title = data.get('title', query.title)
        query.image = data.get('image') if hasattr(data.get('image'), 'read') else query.image
        query.save()
        
        #Translate Content Into Specific Languages
        translating_data = {
            "title":query.title
        }
        translating_fields = [('title', 'str')]
        translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
        
        res_data = {
            "title":query.title,
            "image":query.image.url if query.image else None
        }
        return response(
            success=True,
            message="Experience Page Gallery Updated Succesfully",
            data=res_data
        )

@extend_schema(tags=['Experience Page'])       
class ExperienceSectionOneAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Experience Section One (User and Owner)",
        description="Fetch the details of experience section one, including title, description, and items.",
        responses={
            200: OpenApiResponse(
                description="Experience Section One Retrieved Successfully",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Experience Section One Retrieved Successfully",
                            "data": {
                                "title": "string",
                                "description": "string",
                                "items": [
                                    {
                                        "id": "integer",
                                        "title": "string",
                                        "description": "string",
                                        "image": "string (URL or None)"
                                    }
                                ]
                            }
                        }
                    )
                ]
            )
        }
    )
    
    def get(self, request, *args, **kwargs):
        
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        query = Experience.objects.get_or_create(section='S1')[0]
        res_data = {
            "title":query.title,
            "description":query.description,
            "items":[
                {
                    "id":obj.pk,
                    "title":obj.title,
                    "description":obj.description,
                    "image":obj.image.url if obj.image else None
                }
                for obj in query.items.all().order_by('created_at')
            ]
        }
        return response(
            success=True,
            message="Experience Section One Retrieved Succesfully",
            data=res_data
        )
        
    @extend_schema(
        summary="Update Experience Section One (Owner)",
        description="Update the details of experience section one, including title, description, and items. "
                "Use the 'action' parameter with 'new' to create a new item, and the 'item' parameter to update an existing item.",
        parameters=[
            OpenApiParameter(
                name="action",
                type=OpenApiTypes.STR,
                enum=["new"],
                description="Action to perform: 'new' (Create a new item)"
            ),
            OpenApiParameter(
                name="item",
                type=OpenApiTypes.INT,
                description="ID of the item to be updated"
            )
        ],
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Title of the experience section or item."
                    },
                    "description": {
                        "type": "string",
                        "description": "Description of the experience section or item."
                    },
                    "image": {
                        "type": "string",
                        "format": "binary",
                        "description": "Image for the experience item (required when creating a new item)."
                    }
                }
            }
        },
        responses={
            200: OpenApiResponse(
                description="Success Response",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Experience Section Updated",
                        value={
                            "success": True,
                            "message": "Experience Section One Updated Successfully"
                        }
                    ),
                    OpenApiExample(
                        name="New Item Created",
                        value={
                            "success": True,
                            "message": "Experience Section One Item Created Successfully"
                        }
                    ),
                    OpenApiExample(
                        name="Item Updated",
                        value={
                            "success": True,
                            "message": "Experience Section One Item Updated Successfully"
                        }
                    )
                ]
            )
        }
    )
        
    def post(self, request, *args, **kwargs):
        
        data = request.data
        query = Experience.objects.get_or_create(section='S1')[0]
        
        # Create a New Object for Experience Section Three Item
        action_param = request.query_params.get('action', None)
        if action_param and action_param == 'new':
            obj = ExperienceItem.objects.create(experience=query)
            obj.title = data.get('title', None)
            obj.description = data.get('description', None)
            obj.image = data.get('image') if hasattr(data.get('image'), 'read') else None
            obj.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":obj.title,
                "description": obj.description
            }
            translating_fields = [('title', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, obj._meta.model_name, obj.pk)
            
            return response(
                success=True,
                message="Experience Section One Item Created Succesfully"
            )
        
        # Update Experience Section One Item if they pass the item parameter
        item_param = request.query_params.get('item', None)
        if item_param and ExperienceItem.objects.filter(pk=item_param).exists():
            ex_item_obj = ExperienceItem.objects.get(pk=item_param)
            ex_item_obj.title = data.get('title', ex_item_obj.title)
            ex_item_obj.description = data.get('description', ex_item_obj.description)
            ex_item_obj.image = data.get('image') if hasattr(data.get('image'), 'read') else ex_item_obj.image
            ex_item_obj.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":ex_item_obj.title,
                "description": ex_item_obj.description
            }
            translating_fields = [('title', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, ex_item_obj._meta.model_name, ex_item_obj.pk)
            
            return response(
                success=True,
                message="Experience Section One Item Updated Succesfully"
            )
        
        query.title = data.get('title', query.title)
        query.description = data.get('description', query.description)
        query.save()
        
        #Translate Content Into Specific Languages
        translating_data = {
            "title":query.title,
            "description": query.description
        }
        translating_fields = [('title', 'str'), ('description', 'str')]
        translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
        
        return response(
            success=True,
            message="Experience Section One Updated Succesfully"
        )

@extend_schema(tags=['Experience Page'])      
class ExperienceSectionTwoAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Experience Section Two (User and Owner)",
        description="Fetch the details of experience section two, including title and items.",
        parameters=[
            OpenApiParameter(
                name="view",
                type=OpenApiTypes.STR,
                enum=["user", "owner"],
                required=True,
                description="View parameter: 'user' (User view) or 'owner' (Owner view)"
            )
        ],
        responses={
            200: OpenApiResponse(
                description="Experience Section Two Retrieved Successfully",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Experience Section Two Retrieved Successfully",
                            "data": {
                                "title": "string",
                                "description": "string",
                                "items": [
                                    {
                                        "id": "integer",
                                        "code":"integer",
                                        "title": "string"
                                    }
                                ]
                            }
                        }
                    )
                ]
            )
        }
    )
    
    def get(self, request, *args, **kwargs):
        
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        query = Experience.objects.get_or_create(section='S2')[0]
        view_pram = request.query_params.get('view', None)
        if view_pram not in ['user', 'owner']:
            return response(
                success=False,
                message="view parameter must be 'user' or 'owner'"
            )
        if view_pram == 'owner':
            res_data = {
                "title":query.title,
                "description":query.description,
                "items":[
                    {
                        "id":obj.pk,
                        "code":obj.tile,
                        "title":obj.title,
                    }
                    for obj in query.items.all().order_by('created_at')
                ]
            }
            return response(
                success=True,
                message="Experience Section Two Retrieved Succesfully",
                data=res_data
            )
        elif view_pram == 'user':
            res_data = {
                "title":query.title,
                "description":query.description,
                "items":[
                    {
                        "id":obj.pk,
                        "title":obj.title,
                        "code":obj.tile,
                        "description":obj.description,
                        "sub_description":obj.sub_description,
                        "icon":obj.image.url if obj.image else None
                    }
                    for obj in query.items.all().order_by('created_at')
                ]
            }
            return response(
                success=True,
                message="Experience Section Two Retrieved Succesfully",
                data=res_data
            )
        return response(
            success=True,
            message="Experience Section Two Retrieved Succesfully",
            data=res_data
        )
        
    @extend_schema(
        summary="Update Experience Section Two (Owner)",
        description="Update the title and items of experience section two. Use the 'action' parameter with 'new' to create a new item.",
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"}
                },
            }
        },
        responses={
            200: OpenApiResponse(
                description="Experience Section Two Updated Successfully",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Experience Section Two Updated Successfully"
                        }
                    )
                ]
            )
        }
    )
        
    def post(self, request, *args, **kwargs):
        
        data = request.data
        query = Experience.objects.get_or_create(section='S2')[0]
        
        #Create a New Object for Experience Section Three Item
        action_param = request.query_params.get('action', None)
        if action_param and action_param == 'new':
            obj = ExperienceItem.objects.create(experience=query)
            obj.title = data.get('title', None)
            obj.description = data.get('description', None)
            obj.sub_description = data.get('sub_description', None)
            obj.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":obj.title,
                "description": obj.description,
                "sub_description": obj.sub_description
            }
            translating_fields = [('title', 'str'), ('description', 'str'), ('sub_description', 'str')]
            translate_content.delay(translating_data, translating_fields, obj._meta.model_name, obj.pk)
            
            return response(
                success=True,
                message="Experience Section Two Item Created Succesfully"
            )
    
        query.title = data.get('title', query.title)
        query.description = data.get('description', query.description)
        query.save()
        
        #Translate Content Into Specific Languages
        translating_data = {
            "title":query.title,
            "description": query.description
        }
        translating_fields = [('title', 'str'), ('description', 'str')]
        translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
        
        return response(
            success=True,
            message="Experience Section Two Updated Succesfully"
        )

@extend_schema(tags=['Experience Page']) 
class ExperienceSectionTwoItemAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Experience Section Two Item (User and Owner)",
        description="Retrieve details of a specific experience section two item.",
        responses={
            200: OpenApiResponse(
                description="Experience Section Two Item Retrieved Successfully",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Experience Section Two Item Retrieved Successfully",
                            "data": {
                                "id": "integer",
                                "code":"integer",
                                "title": "string",
                                "description": "string",
                                "sub_description": "string",
                                "icon": "string (URL or None)"
                            }
                        }
                    )
                ]
            )
        }
    )
    
    def get(self, request, pk):
        
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        query = ExperienceItem.objects.get(pk=pk)
        res_data = {
            "id":query.pk,
            "title":query.title,
            "code":query.tile,
            "description":query.description,
            "sub_description":query.sub_description,
            "icon":query.image.url if query.image else None
        }
        return response(
            success=True,
            message="Experience Section Two Item Retrieved Succesfully",
            data=res_data
        )
        
    @extend_schema(
        summary="Update Experience Section Two Item (Owner)",
        description="Update the title, description, and sub-description of a specific experience section two item.",
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "sub_description": {"type": "object", "description": "Sub-description of the item."},
                    "icon": {"type": "string", "format": "binary", "description": "Icon for the item"}
                },
            }
        },
        responses={
            200: OpenApiResponse(
                description="Experience Section Two Item Updated Successfully",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Experience Section Two Item Updated Successfully"
                        }
                    )
                ]
            )
        }
    )
        
    def post(self, request, pk):
        
        data = request.data
        query = ExperienceItem.objects.get(pk=pk)
        
        query.title = data.get('title', query.title)
        query.description = data.get('description', query.description)
        query.sub_description = json.loads(data.get('sub_description')) if data.get('sub_description') else query.sub_description
        query.image = data.get('icon') if hasattr(data.get('icon'), 'read') else query.image
        query.save()
        
        #Translate Content Into Specific Languages
        translating_data = {
            "title":query.title,
            "description": query.description,
            "sub_description": query.sub_description
        }
        translating_fields = [('title', 'str'), ('description', 'str'), ('sub_description', 'str')]
        translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)
        
        return response(
            success=True,
            message="Experience Section Two Item Updated Succesfully"
        )

@extend_schema(tags=['Experience Page'])
class ExperienceSectionThreeAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    @extend_schema(
        summary="Retrieve Experience Section Three (User and Owner)",
        description="Fetch the details of experience section three, including title, description, and items.",
        responses={
            200: OpenApiResponse(
                description="Experience Section Three Retrieved Successfully",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Experience Section Three Retrieved Successfully",
                            "data": {
                                "title": "string",
                                "description": "string",
                                "items": [
                                    {
                                        "id": "integer",
                                        "title": "string",
                                        "description": "string",
                                        "image": "string (URL or None)"
                                    }
                                ]
                            }
                        }
                    )
                ]
            )
        }
    )
    
    
    def get(self, request, *args, **kwargs):
        
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        urls = [
            "https://www.tripadvisor.in/Restaurant_Review-g488129-d1218633-Reviews-Forodhani_Gardens-Stone_Town_Zanzibar_City_Zanzibar_Island_Zanzibar_Archipelago.html?m=69573",
            "https://www.tripadvisor.in/Tourism-g488129-Stone_Town_Zanzibar_City_Zanzibar_Island_Zanzibar_Archipelago-Vacations.html",
            "https://www.tripadvisor.in/Attraction_Review-g488129-d1936924-Reviews-The_Old_Fort_Ngome_Kongwe-Stone_Town_Zanzibar_City_Zanzibar_Island_Zanzibar_Archi.html",
            "https://www.tripadvisor.in/AttractionProductReview-g488129-d20353604-Prison_Island_and_Stone_Town_Private_Tour_in_Zanzibar-Stone_Town_Zanzibar_City_Zan.html",
            "https://www.tripadvisor.in/AttractionProductReview-g488129-d17419438-Jozani_Forest_Tour-Stone_Town_Zanzibar_City_Zanzibar_Island_Zanzibar_Archipelago.html",
            "https://www.tripadvisor.in/AttractionProductReview-g482884-d19783389-Spice_Tour_Stone_Town_Tour_Prison_Island-Zanzibar_Island_Zanzibar_Archipelago.html"
        ]
        
        query = Experience.objects.get_or_create(section='S3')[0]
        res_data = {
            "title":query.title,
            "description":query.description,
            "items":[
                {
                    "id":obj.pk,
                    "title":obj.title,
                    "description":obj.description,
                    "url": urls[count],
                    "image":obj.image.url if obj.image else None
                }
                for count, obj in enumerate(query.items.all().order_by('created_at'))
            ]
        }
        return response(
            success=True,
            message="Experience Section Three Retrieved Succesfully",
            data=res_data
        )
        
    @extend_schema(
        summary="Update Experience Section Three (Owner)",
        description=(
            "Update the title and items of experience section three. "
            "Use the 'action' parameter with 'new' to create a new item."
        ),
        parameters=[
            OpenApiParameter(
                name="action",
                type=OpenApiTypes.STR,
                enum=["new"],
                description="Use 'new' to create a new item."
            )
        ],
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Title of the experience section or item."
                    },
                    "description": {
                        "type": "string",
                        "description": "Description of the experience section or item."
                    }
                }
            },
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "image": {
                        "type": "string",
                        "format": "binary",
                        "description": "Image for the experience item (only required for item creation)."
                    }
                }
            }
        },
        responses={
            200: OpenApiResponse(
                description="Success Response",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Section Updated",
                        value={
                            "success": True,
                            "message": "Experience Section Three Updated Successfully"
                        }
                    ),
                    OpenApiExample(
                        name="New Item Created",
                        value={
                            "success": True,
                            "message": "Experience Section Three Item Created Successfully"
                        }
                    )
                ]
            )
        }
    )
    def post(self, request, *args, **kwargs):
        
        data = request.data
        query = Experience.objects.get_or_create(section='S3')[0]

        # Create a new ExperienceItem if action=new is provided
        if request.query_params.get('action') == 'new':
            obj = ExperienceItem.objects.create(
                experience=query,
                title=data.get('title', ""),
                description=data.get('description', ""),
                image=data.get('image') if hasattr(data.get('image'), 'read') else None
            )
            obj.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":obj.title,
                "description": obj.description
            }
            translating_fields = [('title', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, obj._meta.model_name, obj.pk)
            
            return response(
                success=True,
                message="Experience Section Three Item Created Successfully"
            )

        # Update Section Three details
        query.title = data.get('title', query.title)
        query.description = data.get('description', query.description)
        query.save()
        
        #Translate Content Into Specific Languages
        translating_data = {
            "title":query.title,
            "description": query.description
        }
        translating_fields = [('title', 'str'), ('description', 'str')]
        translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)

        return response(
            success=True,
            message="Experience Section Three Updated Successfully"
        )


@extend_schema(tags=['Experience Page'])
class ExperienceSectionThreeItemAPIView(APIView):
    permission_classes = [IsOwnerOrReadOnly]

    @extend_schema(
        summary="Retrieve Experience Section Three Item",
        description="Fetch details of a specific experience section three item by ID.",
        responses={
            200: OpenApiResponse(
                description="Successful retrieval",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Experience Section Three Item Retrieved Successfully",
                            "data": {
                                "id": 1,
                                "title": "Experience Title",
                                "description": "Experience Description",
                                "image": "https://example.com/image.jpg"
                            }
                        }
                    )
                ]
            ),
            404: OpenApiResponse(
                description="Item not found",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Not Found Example",
                        value={
                            "success": False,
                            "message": "ExperienceItem matching query does not exist."
                        }
                    )
                ]
            )
        }
    )
    def get(self, request, pk):
        
        lang_param = get_lang_code(request)
        translation.activate(lang_param)
        
        try:
            query = ExperienceItem.objects.get(pk=pk)
            res_data = {
                "id": query.pk,
                "title": query.title,
                "description": query.description,
                "image": query.image.url if query.image else None
            }
            return response(
                success=True,
                message="Experience Section Three Item Retrieved Successfully",
                data=res_data
            )
        except ExperienceItem.DoesNotExist:
            return response(
                success=False,
                message="ExperienceItem matching query does not exist."
            )

    @extend_schema(
        summary="Update Experience Section Three Item",
        description="Update title, description, or image of an existing experience section three item.",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title of the experience item."},
                    "description": {"type": "string", "description": "Description of the experience item."},
                    "image": {
                        "type": "string",
                        "format": "binary",
                        "description": "Image file for the experience item (optional)."
                    }
                }
            }
        },
        responses={
            200: OpenApiResponse(
                description="Successful update",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Success Example",
                        value={
                            "success": True,
                            "message": "Experience Section Three Item Updated Successfully"
                        }
                    )
                ]
            ),
            404: OpenApiResponse(
                description="Item not found",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Not Found Example",
                        value={
                            "success": False,
                            "message": "ExperienceItem matching query does not exist."
                        }
                    )
                ]
            )
        }
    )
    def post(self, request, pk):
        data = request.data
        try:
            query = ExperienceItem.objects.get(pk=pk)
            query.title = data.get('title', query.title)
            query.description = data.get('description', query.description)
            query.image = data.get('image') if hasattr(data.get('image'), 'read') else query.image
            query.save()
            
            #Translate Content Into Specific Languages
            translating_data = {
                "title":query.title,
                "description": query.description
            }
            translating_fields = [('title', 'str'), ('description', 'str')]
            translate_content.delay(translating_data, translating_fields, query._meta.model_name, query.pk)

            return response(
                success=True,
                message="Experience Section Three Item Updated Successfully"
            )
        except ExperienceItem.DoesNotExist:
            return response(
                success=False,
                message="ExperienceItem matching query does not exist."
            )


"""Experience Page Function End Here"""

class TestAPI(APIView):
    permission_classes = [IsOwnerOrReadOnly]
    
    def post(self, request):
        
        
        
        return response(
            success=True,
            message="done"
        )
        

