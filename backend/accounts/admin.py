from django.contrib import admin
from .models import Preferences, User, UserAISettings

admin.site.register(User)
admin.site.register(Preferences)
admin.site.register(UserAISettings)
