# Write your serialisers here
from rest_framework import serializers
from .models import Album, Song, AlbumTracklistItem

class AlbumSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField('get_url')
    tracks = serializers.SerializerMethodField('get_tracks')
    cover_image = serializers.ImageField(required=False)
    description_short = serializers.SerializerMethodField('truncate_description')
    release_year = serializers.SerializerMethodField('get_year')
    total_playtime = serializers.SerializerMethodField('get_playtime')

    def get_url(self, obj):
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(f'/api/albums/{obj.id}')
        return None

    def get_tracks(self, album):
        tracklist_items = AlbumTracklistItem.objects.filter(album=album).order_by('position')
        return SongSerializer([item.song for item in tracklist_items], many=True, context=self.context).data
    
    def get_image_url(self, album):
        request = self.context.get('request')
        if album.cover_image and request:
            cover_image = request.build_absolute_uri(album.cover_image.url)

    def truncate_description(self, album):
        if album.description:
            return (album.description[:255])
        return None
    
    def get_year(self, album):
        return album.release_date.year
    
    def get_playtime(self, album):
        if not album.tracks:
            return 0
        else:
            total = 0
            for song in album.tracks.all():
                total += song.length
            return total

    class Meta:
        model = Album
        fields = [
            'id',
            'url',
            'cover_image',
            'title',
            'description',
            'artist',
            'price',
            'format',
            'tracks',
            'release_date',
            'release_year',
            'description_short',
            'total_playtime'
        ]


class SongSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField('get_url')

    def get_url(self, obj):
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(f'/api/songs/{obj.id}')
        return None

    class Meta:
        model = Song
        fields = ['id', 'url', 'title', 'length']

class AlbumTracklistItemSerializer(serializers.ModelSerializer):
    song = serializers.PrimaryKeyRelatedField(queryset=Song.objects.all())
    url = serializers.SerializerMethodField('get_url')

    def get_url(self, obj):
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(f'/api/tracklists/{obj.id}')
        return None

    class Meta:
        model = AlbumTracklistItem
        fields = ['id', 'url', 'album', 'song', 'position']