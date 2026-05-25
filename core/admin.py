from django.contrib import admin
from core.models import *
from modeltranslation.admin import TranslationAdmin

class PageGalleryImagesStackedInline(admin.StackedInline):
    model = PageGalleryImage
    extra = 0
    ordering = ('created_at',)

@admin.register(PageGallery)
class PageGallery(TranslationAdmin):
    list_display = ['pk', 'title', 'navbar', 'is_active']
    inlines = [PageGalleryImagesStackedInline]

"""Dining Admin Start Here"""

class DiningSectionAdminInline(admin.StackedInline):
    model = DiningSection
    extra = 0

@admin.register(Dining)
class DiningAdmin(TranslationAdmin):
    list_display = [ 'pk','title', 'section','created_at', 'updated_at']
    search_fields = ['title', 'description', 'section']
    list_filter = ['is_active']
    ordering = ['created_at']
    inlines = [DiningSectionAdminInline]
    
@admin.register(DiningSection)
class DiningSectionAdmin(TranslationAdmin):
    list_display = ['pk', 'menu_time', 'section__section']
    
@admin.register(DiningSectionItem)
class DiningSectionItemAdmin(TranslationAdmin):
    list_display = ['pk', 'time__menu_time']
    
"""Dining Admin End Here"""

"""Wellness Admin Start Here""" 

class WellnessSectionOneInline(admin.StackedInline): 
    model = WellnessSectionOne
    extra = 0  

class WellnessSectionTwoInline(admin.StackedInline): 
    model = WellnessSectionTwo 
    extra = 0
class WellnessSectionThreeInline(admin.StackedInline): 
    model = WellnessSectionThree 
    extra = 0
@admin.register(Wellness)
class WellnessAdmin(TranslationAdmin):
    list_display = ['pk', 'title', 'section']
    list_filter = ['is_active', 'section']
    
    def change_view(self, request, object_id, form_url = '', extra_context = None):
        obj = self.get_object(request, object_id)
        if obj.section == 'S1':
            self.inlines = [WellnessSectionOneInline]
        elif obj.section == 'S2':
            self.inlines = [WellnessSectionTwoInline]
        elif obj.section == 'S3':
            self.inlines = [WellnessSectionThreeInline]
        else:
            self.inlines = []
        return super().change_view(request, object_id, form_url, extra_context)
    
"""Wellness Admin End Here"""

"""Accommodation Admin Start Here"""

class AccommodationDetailItemInline(admin.StackedInline):
    model = AccommodationDetailItem
    extra = 0

@admin.register(AccommodationDetail)    
class AccommodationDetailAdmin(TranslationAdmin):
    list_display = ['pk', 'title']
    inlines = [AccommodationDetailItemInline]

class AccommodationDetailInline(admin.StackedInline):
    model = AccommodationDetail
    extra = 0

@admin.register(Accommodation)
class AccommodationAdmin(TranslationAdmin):
    list_display = ['pk', 'title']
    ordering = ('created_at',)
    inlines = [AccommodationDetailInline]


"""Accommodation Admin End Here"""

"""Splash Screen Admin Starts Here """

class SplashScreenImageInline(admin.StackedInline):
    model = SplashScreenImage
    extra = 0

@admin.register(SplashScreen)
class SplashScreenAdmin(TranslationAdmin):
    list_display = ['pk', 'title_one', 'is_active']
    ordering = ('created_at',)
    list_filter = ('is_active',)
    list_editable = ('is_active',)
    inlines = [SplashScreenImageInline]
    
"""Splash Screen Admin End Here"""

"""User Review Admin Starts Here"""

@admin.register(UserReview)
class UserReviewAdmin(TranslationAdmin):
    list_display = ['pk', 'name', 'designation', 'rating']
    ordering = ('created_at',)
    
"""User Review Admin End Here"""

"""Special Event Admin Start Here"""

@admin.register(SpeacialEvent)
class SpecialEventAdmin(TranslationAdmin):
    list_display = ['pk', 'title']
    
class SpecialEventItemImageInline(admin.StackedInline):
    model = SpecialEventItemImage
    extra = 0

@admin.register(SpecialEventItem)
class SpecialEventItemAdmin(TranslationAdmin):
    list_display = ['pk', 'title']
    inlines = [SpecialEventItemImageInline]

"""Special Event Admin Ends Here"""

"""Experience Page Admin Start's Here"""

class ExperienceItemInline(admin.StackedInline):
    model = ExperienceItem
    extra = 0

@admin.register(Experience)
class ExperienceAdmin(TranslationAdmin):
    list_display = ['pk', 'title']
    inlines = [ExperienceItemInline]

"""Experiebce Page Admin End's Here"""

"""Contact Us Admin Start's Here"""
@admin.register(ContactUs)
class ContactUsAdmin(admin.ModelAdmin):
    list_display = ['pk', 'name', 'status']
    list_filter = ['status']
    ordering = ('created_at',)
    
"""Contact Us Admin End's Here"""