from django.contrib import admin
from django.urls import path, include
from core.reset_pasword import ResetPasswordView
from core.views import *


urlpatterns = [
    #"""Dining Page Urls Start Here"""
    path('dining/gallery/',DiningGalleryAPIView.as_view(),name='dining-gallery'),
    path('dining/section/one/', DiningSectionOneAPIView.as_view(), name='dining_section_one'),
    path('dining/section/one/<str:time>/', DiningSectionOneItemAPIView.as_view(), name='dining_section_one_item'),
    path('dining/section/two/', DiningSectionTwoAPIView.as_view(), name='dining_section_two'),
    path('dining/section/three/',DiningSectionThreeAPIView.as_view(), name='dining_section_three'),
    path('dining/section/three/<int:pk>/',DiningSectionThreeItemAPIView.as_view(), name='dining_section_three_item'),
    path("dining/section/four/", DiningSectionFourAPIView.as_view(), name="dining_section_four"),
    path("dining/section/four/<str:time>/", DiningSectionFourItemAPIView.as_view(), name="dining_section_four_item"),
    #"""Dining Page Urls End Here"""
    
    #"""Wellness Page Urls Start Here"""
    path('wellness/gallery/', WellnessPageGalleryAPIView.as_view(), name='wellness_gallery'),
    path('wellness/section/one/', WellnessSectionOneAPIView.as_view(), name='wellness_section_one'),
    path('wellness/section/one/item/', WellnessSectionOneItemAPIView.as_view(), name='wellness_section_one_items'),
    # path('wellness/section/two/', WellnessSectionTwoAPIView.as_view(), name='wellness_section_two'),
    # path('wellness/section/two/<int:pk>/', WellnessSectionTwoItemAPIView.as_view(), name='wellness_section_two_items'),
    path('wellness/section/three/', WellnessSectionThreeAPIView.as_view(), name='wellness_section_three'),
    path('wellness/section/three/<int:pk>/', WellnessSectionThreeItemAPIView.as_view(), name='wellness_section_three_items'),
    #"""Wellness Page Urls End Here"""
    
    #"""Accommodation Page Urls Start Here"""
    path('accommodation/',AccommodationAPIView.as_view(), name='accommodation'),
    path('accommodation/gallery/<int:pk>/',AccommodationDetailGalleryAPIView.as_view(), name='accommodation_gallery'),
    path('accommodation/detail/<int:pk>/',AccommodationDetailAPIView.as_view(), name='accommodation_detail_view'),
    path('accommodation/detail/item/<int:pk>/',AccommodationDetailItemAPIView.as_view(),name='accommodation_detail_item'),
    path("accommodation/footer/<int:pk>/", AccommodationDetailFooterAPIView.as_view(), name="accommodation-footer"),
    #"""Accommodation Page Urls End Here"""
    
    #"""User Review Page Urls Start Here"""
    path('user-review/',UserReviewsListAPIView.as_view(), name='user_review'),
    path('user-review/<int:pk>/',UserReviewAPIView.as_view(),name='user-review-action'),
    #"""User Review Page Urls End Here"""
    
    #"""Splash Screen Urls Start Here"""
    path('splash-screen/',SplashScreensListAPIView.as_view(), name='splash_screen'),
    path('splash-screen/<int:pk>/',SplashScreenAPIView.as_view(),name='splash-screen-action'),
    #"""Splash Screen Page Urls End Here"""
    
    #"""Gallery Urls Start Here"""
    path("gallery/", GalleryAPIView.as_view(), name="gallery-page"),
    path("gallery/photos/", GalleryPhotosAPIView.as_view(), name="gallery-photos"),
    path("gallery/videos/", GalleryVideosAPIView.as_view(), name="gallery-videos"),
    #"""Gallery Page Urls End Here"""
    
    #"""Contact Us Urls Start Here"
    path("contact-us/", ContactUsAPIView.as_view(), name="contact_us"),
    #"""Contact Us Urls End Here"""
    
    #"""Speacial Event Urls Start Here"""
    path("speacial-event/gellery/", SpeacialEventGalleryAPIView.as_view(), name="speacial-event-gallery"),
    path("speacial-event/", SpeacialEventAPIView.as_view(), name="speacial-event"),
    path("speacial-event/<int:pk>/", SpeacialEventItemAPIView.as_view(), name="speacial-event-item"),
    #"""Speacial Event Urls End Here"""
    
    #"""Experience Urls Start Here"""
    path("experience/gallery/", ExperienceGalleryAPIView.as_view(), name="experience-gallery"),
    path("experience/section-one/", ExperienceSectionOneAPIView.as_view(), name="experience-section-one"),
    path("experience/section-two/", ExperienceSectionTwoAPIView.as_view(), name="experience-section-two"),
    path('experience/section-two/<int:pk>/', ExperienceSectionTwoItemAPIView.as_view(), name='experience-section-two-item'),
    path("experience/section-three/", ExperienceSectionThreeAPIView.as_view(), name="experience-section-three"),
    path('experience/section-three/<int:pk>/', ExperienceSectionThreeItemAPIView.as_view(), name='experience-section-three-item'),
    #"""Experience Urls End Here"""
    
    #"""Reset Password Url Start Here"""
    path('reset-password/', ResetPasswordView.as_view(), name='reset_password'),
    #"""Reset Password Url End Here"""
    
    path('test/',TestAPI.as_view(),name='test')
]