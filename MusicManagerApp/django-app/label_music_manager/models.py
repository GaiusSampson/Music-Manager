# Write your models here
from django.db import models
from django.contrib.auth.models import User, Permission
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from datetime import timedelta
from django.utils import timezone
from django.utils.text import slugify

class Album(models.Model):

    class Format(models.TextChoices):
        HIGH = ('DD', _('Digital download'))
        MEDIUM = ('CD', _('CD'))
        LOW = ('VL', _('Vinyl'))

    
    def validate_price(value):
        if value < 0 or value > 999.99:
            raise ValidationError(
                _((f'{value} is not a valid price')),
                params={'value': value})
        
    #ensure date is no longer than 3 years away
    def validate_date(value):
        max_date = timezone.now().date() + timedelta(days=3 * 365)
        if value > max_date:
            raise ValidationError(_('The date cannot be more than 3 years in the future.'))


    cover_image = models.ImageField(default='no_cover.jpg', blank=True)
    title = models.CharField(max_length=512)
    description = models.TextField(blank=True, null=True)
    slug = models.SlugField(null=False, unique=True)
    artist = models.CharField(max_length=512)
    price = models.FloatField(validators=[validate_price])
    format = models.CharField(max_length=2, choices=Format.choices)
    tracks = models.ManyToManyField('Song', through="AlbumTracklistItem", related_name='albums')
    release_date = models.DateField(validators=[validate_date])

    def ordered_tracks(self):
        return Song.objects.filter(albumtracklistitem__album=self).order_by('albumtracklistitem__position')

    def save(self, *args, **kwargs):
        self.slug = slugify(self.title)
        #handle case where image may be deleted
        if not self.cover_image:
            self.cover_image = 'no_cover.jpg'
        return super().save(*args, **kwargs)
    
    class Meta:
        unique_together = ('title', 'artist', 'format')
    
class Song(models.Model):

    def validate_length(value):
        if value < 10:
            raise ValidationError(
                _('song must be longer than 10 seconds'),
            )
        
    title = models.CharField(max_length=512)
    length = models.PositiveIntegerField(validators=[validate_length])

class AlbumTracklistItem(models.Model):
    song = models.ForeignKey(Song, on_delete=models.CASCADE)
    album = models.ForeignKey(Album, on_delete=models.CASCADE)
    position = models.PositiveIntegerField(blank=True, null=True)

    class Meta:
        unique_together = ('album', 'song')
        ordering = ['position']


class MusicManagerUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    display_name = models.CharField(max_length=512)

    class Meta:
        permissions = [
            (_("viewer"), _("Viewer: Can view every album")),
            (_("editor"), _("Editor: Can edit and delete every album")),
            (_("artist"), _("Artist: Can edit their own albums"))
           ]


