from modeltranslation.translator import register, TranslationOptions

from core.models import *

@register(PageGallery)
class PageGalleryTranslationOption(TranslationOptions):
    fields = ('title', 'sub_name', 'footer', 'description')
    
@register(PageGalleryImage)
class PageGalleryImageTranslationOption(TranslationOptions):
    fields = ('title',)

@register(Dining)
class DiningTranslationOptions(TranslationOptions):
    fields = ('title', 'description')
    
@register(DiningSection)
class DiningSectionTranslationOptions(TranslationOptions):
    fields = ('title', 'description', 'description_text', 'footer')
    
@register(DiningSectionItem)
class DiningSectionItemTranslationOpetion(TranslationOptions):
    fields = ('title', 'description')
    
@register(Accommodation)
class AccommodationTranslationOptions(TranslationOptions):
    fields = ('title', 'description')
    
@register(AccommodationDetail)
class AccommodationDetailTranslationOptions(TranslationOptions):
    fields = ('title', 'description', 'sub_description')
    
@register(AccommodationDetailItem)
class AccommodationDetailItemTranslationOptions(TranslationOptions):
    fields = ('title', 'description', 'sub_description')
    
@register(Wellness)
class WellnessTranslationOptions(TranslationOptions):
    fields = ('title', 'description')
    
@register(WellnessSectionOne)
class WellnessSectionOneTranslationOptions(TranslationOptions):
    fields = ('title', 'description')

@register(WellnessSectionTwo)
class WellnessSectionTwoTranslationOptions(TranslationOptions):
    fields = ('title', 'description')
    
@register(WellnessSectionThree)
class WellnessSectionThreeTranslationOptions(TranslationOptions):
    fields = ('title', 'sub_title', 'description')
    
@register(UserReview)
class UserReviewTranslationOptions(TranslationOptions):
    fields = ('name', 'designation', 'description')
    
@register(SplashScreen)
class SplashScreenTranslationOptions(TranslationOptions):
    fields = ('title_one', 'title_two', 'title_three', 'title_four', 'description')

@register(SpeacialEvent)
class SpeacialEventTranslationOptions(TranslationOptions):
    fields = ('title', 'description')
    
@register(SpecialEventItem)
class SpecialEventItemTranslationOptions(TranslationOptions):
    fields = ('title', 'description')
    
@register(Experience)
class ExperienceTranslationOptions(TranslationOptions):
    fields = ('title', 'description')
    
@register(ExperienceItem)
class ExperienceItemTranslationOptions(TranslationOptions):
    fields = ('title', 'description', 'sub_description')