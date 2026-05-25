from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
# Create your models here.


class TimeStampModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, editable=False, null=True, blank=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True, editable=False, null=True, blank=True, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        abstract = True

class PageGallery(TimeStampModel):
    NAVBAR_NAMES = (
        ('W', 'Wellness'), 
        ('D', 'Dining'), 
        ('A', 'Accommodation'),
        ('G', 'Gallery'), 
        ('P', 'Photos'), 
        ('V', 'Videos'), 
        ('SP', 'Speacial Events'),
        ('E', 'Experience'),
    )
    navbar = models.CharField(max_length=255, choices=NAVBAR_NAMES, null=True, blank=True)
    title = models.CharField(max_length=255, null=True, blank=True)
    sub_name = models.CharField(max_length=255, null=True, blank=True)
    footer = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    image = models.ImageField(upload_to='gallery/', null=True, blank=True)
    
    #Related Page Objects
    accommodation = models.ForeignKey('Accommodation', on_delete=models.CASCADE, null=True, blank=True)
    
    def __str__(self):
        return f"Gallery Of {self.get_navbar_display()}{f' ({self.title})' if self.title else ''}"

    

class PageGalleryImage(TimeStampModel):
    gallery = models.ForeignKey(PageGallery, on_delete=models.CASCADE, blank=True, related_name='gallery_images')
    title = models.CharField(max_length=255, null=True, blank=True)
    image = models.FileField(upload_to='gallery/', null=True, blank=True)
    order = models.PositiveIntegerField(default=1, null=True, blank=True)
    url = models.TextField(null=True, blank=True)
    
    def __str__(self):
        return f"Gallery Image Of {self.gallery.get_navbar_display()}{f' ({self.title})' if self.title else ''} Order: {self.order}"


'''Dining Page Model's Start Here'''

class Dining(TimeStampModel):
    SECTION_TYPE = (
        ('S1', 'Section One'),
        ('S2', 'Section Two'),
        ('S3', 'Section Three'),
        ('S4', 'Section Four')
    )
    title = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='dining/', blank=True, null=True)
    section = models.CharField(max_length=255, blank=True, null=True, choices=SECTION_TYPE)
    file = models.FileField(upload_to='dining/', blank=True, null=True)

    def __str__(self):
        return self.title if self.title else str(self.pk)
    
class DiningSection(TimeStampModel):
    MENU_TYPE = (
        ('BF', 'Breakfast'),
        ('L', 'Lunch'),
        ('D', 'Dinner'),
        ('TT', 'Tea Time'),
        ('BAR','BAR')
    )
    section = models.ForeignKey(Dining, on_delete=models.CASCADE, null=True, blank=True, related_name='dining_section')
    title = models.CharField(max_length=255, blank=True, null=True)
    description = models.JSONField(blank=True, null=True)
    description_text = models.TextField(null=True, blank=True)
    menu_time = models.CharField(max_length=255, choices=MENU_TYPE, null=True, blank=True)
    translated_menu_time = models.JSONField(null=True, blank=True)
    footer = models.CharField(max_length=500, null=True, blank=True)
    image = models.ImageField(upload_to='dining/', blank=True, null=True)
    
    def __str__(self):
        return f"{self.section.section}: {self.menu_time}"
    
class DiningSectionItem(TimeStampModel):
    title = models.CharField(max_length=255, blank=True, null=True)
    description = models.JSONField(blank=True, null=True)
    time = models.ForeignKey(DiningSection, on_delete=models.CASCADE, null=True, blank=True, related_name='section_items')
    image = models.ImageField(upload_to='dining/', blank=True, null=True)

"""Dining Page Model's End Here"""


'''Wellness Page Model's Start Here'''

class Wellness(TimeStampModel):
    SECTION_TYPE = (
        ('S1', 'Section One'),
        ('S2', 'Section Two'),
        ('S3', 'Section Three')
    )
    title = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='dining/', blank=True, null=True)
    section = models.CharField(max_length=255, blank=True, null=True, choices=SECTION_TYPE)
    file = models.FileField(upload_to='dining/', blank=True, null=True)
    url = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.title

class WellnessSectionOne(TimeStampModel):
    section = models.ForeignKey(Wellness, on_delete=models.CASCADE, related_name='wellness_section_one')
    title = models.CharField(max_length=255, blank=True, null=True)
    description = models.JSONField(blank=True, null=True)
    image = models.ImageField(upload_to='wellness/', blank=True, null=True)

class WellnessSectionTwo(TimeStampModel):
    section = models.ForeignKey(Wellness, on_delete=models.CASCADE, related_name='wellness_section_two')
    title = models.CharField(max_length=255, blank=True, null=True)
    description = models.JSONField(blank=True, null=True)
    image = models.ImageField(upload_to='wellness/', blank=True, null=True)

class WellnessSectionThree(TimeStampModel):
    section = models.ForeignKey(Wellness, on_delete=models.CASCADE, related_name='wellness_section_three')
    title = models.CharField(max_length=255, blank=True, null=True)
    sub_title = models.CharField(max_length=255, blank=True, null=True)
    description = models.JSONField(blank=True, null=True)
    image = models.ImageField(upload_to='wellness/', blank=True, null=True)

'''Wellness Page Model's End Here'''

'''Accommodation Model's Start Here'''

class Accommodation(TimeStampModel):
    title = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='accommodation/', blank=True, null=True)
    
    def __str__(self):
        return self.title if self.title else str(self.pk)
    
class AccommodationDetail(TimeStampModel):
    accommodation = models.ForeignKey(Accommodation, on_delete=models.CASCADE, related_name='accommodation_detail')
    title = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    sub_description = models.TextField(blank=True, null=True)
    url = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return self.accommodation.title if self.accommodation.title else str(self.accommodation.pk)
    
class AccommodationDetailItem(TimeStampModel):
    accommodation_detail = models.ForeignKey(AccommodationDetail, on_delete=models.CASCADE, related_name='accommodation_detail_item')
    title = models.CharField(max_length=255, blank=True, null=True)
    description = models.JSONField(blank=True, null=True)
    sub_description = models.JSONField(blank=True, null=True)
    image = models.ImageField(upload_to='accommodation/', blank=True, null=True)
    
    def __str__(self):
        return str(self.pk)

'''Accommodation Model's End Here'''

'''User Review Model's Start Here'''

class UserReview(TimeStampModel):
    name = models.CharField(max_length=255, blank=True, null=True)
    designation = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    rating = models.PositiveIntegerField(default=1, blank=True, null=True, validators=[MinValueValidator(1), MaxValueValidator(5)])
    image = models.ImageField(upload_to='user_review/', blank=True, null=True)
    
    def __str__(self):
        return f"Review of {self.name}({self.designation})"

'''User Review Model's End Here'''

'''Splash Screen Model's Start Here'''

class SplashScreen(TimeStampModel):
    title_one = models.CharField(max_length=255, null=True, blank=True)
    title_two = models.CharField(max_length=255, null=True, blank=True)
    title_three = models.CharField(max_length=255, null=True, blank=True)
    title_four = models.CharField(max_length=255, null=True, blank=True)
    description = models.JSONField(null=True, blank=True)
    
    def __str__(self):
        return self.title_one if self.title_one else str(self.pk)
    
class SplashScreenImage(TimeStampModel):
    ss = models.ForeignKey(SplashScreen, on_delete=models.CASCADE, blank=True, null=True, related_name='ss_images')
    order = models.IntegerField(null=True, blank=True)
    image = models.ImageField(upload_to='splashscreen/')
    
    def __str__(self):
        return str(self.order)

'''Splash Screen Model's End Here'''

'''Contact Us Model's Start Here'''

class ContactUs(TimeStampModel):
    OPTIONS = (('N', 'New'), ('C', 'Closed'), ('R', 'Responded'))
    name = models.CharField(max_length=255, null=True, blank=True)
    email = models.EmailField(max_length=255, null=True, blank=True)
    phone = models.BigIntegerField(null=True, blank=True)
    status = models.CharField(max_length=55, null=True, blank=True, choices=OPTIONS, default='N')
    message = models.TextField(null=True, blank=True)
    
'''Contact Us Model's End Here'''

'''Speacial Events Model's Start Here'''

class SpeacialEvent(TimeStampModel):
    title = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    
    def __str__(self):
        return self.title
    
class SpecialEventItem(TimeStampModel):
    speacial_event = models.ForeignKey(SpeacialEvent, on_delete=models.CASCADE, blank=True, related_name='items')
    title = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    
    def __str__(self):
        return self.title if self.title else str(self.pk)
    
class SpecialEventItemImage(TimeStampModel):
    sp_item = models.ForeignKey(SpecialEventItem, on_delete=models.CASCADE, blank=True, related_name='images')
    order = models.PositiveIntegerField(null=True, blank=True)
    Image = models.FileField(upload_to='speacialevent/', blank=True)
    
    def __str__(self):
        return str(self.pk)

'''Special Events Model's End Here'''

'''Experience Model's Start Here'''

class Experience(TimeStampModel):
    SECTION_TYPE = (
        ('S1', 'Section One'),
        ('S2', 'Section Two'),
        ('S3', 'Section Three')
    )
    section = models.CharField(max_length=255, blank=True, null=True, choices=SECTION_TYPE)
    title = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(blank=True, null=True)
    
class ExperienceItem(TimeStampModel):
    TILES = (('T1', 'Tile One'), ('T2', 'Tile Two'), ('T3', 'Tile Three'), ('T4', 'Tile Four'))
    tile = models.CharField(max_length=255, blank=True, null=True, choices=TILES)
    experience = models.ForeignKey(Experience, on_delete=models.CASCADE, null=True, blank=True, related_name='items')
    title = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    sub_description = models.JSONField(blank=True, null=True)
    image = models.FileField(upload_to='experience/', blank=True, null=True)

'''Experience Model's End Here'''
