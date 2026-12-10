from django.contrib import admin
from .models import Outfit, OutfitFeedback, OutfitItem

admin.site.register(Outfit)
admin.site.register(OutfitItem)
admin.site.register(OutfitFeedback)
