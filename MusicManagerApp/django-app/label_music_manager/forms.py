# If you require forms, write them here
from django import forms
from .models import Album, Song, AlbumTracklistItem, User
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Div, Submit, HTML, Button, Row, Field
from crispy_forms.bootstrap import AppendedText, PrependedText, FormActions
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.forms import UserCreationForm

class AlbumForm(forms.ModelForm):
    tracks = forms.ModelMultipleChoiceField(
        queryset=Song.objects.all(),
        widget=forms.SelectMultiple(attrs={'size': 5}),
        label=_('Select existing songs to add (Hold CTRL to select multiple)'),
        required=False
    )

    class Meta:
        model = Album
        fields = [
            'cover_image',
            'title',
            'description',
            'artist',
            'price',
            'format',
            'release_date',
            'tracks'
        ]
    def __init__(self, *args, **kwargs):
        super(AlbumForm, self).__init__(*args, **kwargs)

        self.fields['tracks'].label_from_instance = lambda obj: (obj.title.upper() + " " + str(obj.length) + "s")

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")