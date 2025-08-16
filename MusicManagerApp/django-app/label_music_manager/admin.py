from django.contrib import admin
from label_music_manager.models import MusicManagerUser
from django.contrib.auth.models import User, Permission

admin.site.register(MusicManagerUser)
admin.site.register(Permission)

