# Write your tests here. Use only the Django testing framework.
from django.test import TestCase
from django.urls import resolve, reverse
from . import views, api_views
from .models import Album, Song, AlbumTracklistItem, MusicManagerUser
from .forms import AlbumForm
from django.core.exceptions import ValidationError
from datetime import timedelta
from django.utils import timezone
from django.db import IntegrityError
from django.contrib.auth.models import User, Permission
import json

def setup_model_data():
        Album.objects.create(
            title = "Biggest Hits Compilation",
            artist = "Songster",
            price = 1.99,
            format = "DD",
            release_date = "2023-06-06"
            )
        Album.objects.create(
            cover_image = "music-for-cats.png",
            title = "Music for Cats",
            artist = "MyCatMusicCo",
            description = "Your cats will enjoy",
            price = 35,
            format = "VL",
            release_date = "2023-06-06"
            )
        
        Song.objects.create(title = "its too loud", length = 294)
        Song.objects.create(title = "Running without a care at 4am", length = 1000)
        Song.objects.create(title = "Snoozing all day", length = 1505)
        Song.objects.create(title = "My bowl is empty (again) (sad version)", length = 340)

        AlbumTracklistItem.objects.create(
            album = Album.objects.get(title = "Biggest Hits Compilation"),
            song = Song.objects.get(title = "its too loud")
            )
        
        AlbumTracklistItem.objects.create(
            album = Album.objects.get(title = "Music for Cats"),
            song = Song.objects.get(title = "Running without a care at 4am"),
            position = 3
            )
        
        AlbumTracklistItem.objects.create(
            album = Album.objects.get(title = "Music for Cats"),
            song = Song.objects.get(title = "Snoozing all day"),
            position = 1
            )
        
        AlbumTracklistItem.objects.create(
            album = Album.objects.get(title = "Music for Cats"),
            song = Song.objects.get(title = "My bowl is empty (again) (sad version)"),
            position = 2
            )

class TestUrlsResolve(TestCase):

    def test_get_albums_url_resolves(self):
        url = reverse('index')
        self.assertEquals(resolve(url).func, views.album_view)

    def test_get_single_album_url_resolves(self):
        url = reverse('album-list-one', args=[7])
        self.assertEquals(resolve(url).func, views.single_album_view)

    def test_get_single_album_slug_url_resolves(self):
        url = reverse('album-list-one', args=[12, None])
        self.assertEquals(resolve(url).func, views.single_album_view)

        url = reverse('album-list-one', args=[12, 'example-slug'])
        self.assertEquals(resolve(url).func, views.single_album_view)

    def test_new_album_url_resolves(self):
        url = reverse('album-new')
        self.assertEquals(resolve(url).func, views.new_album_form_view)

    def test_create_album_url_resolves(self):
        url = reverse('album-create')
        self.assertEquals(resolve(url).func, views.create_album_view)

    def test_delete_album_url_resolves(self):
        url = reverse('album-delete-one',  args=[723])
        self.assertEquals(resolve(url).func, views.delete_album_view)

    def test_edit_album_url_resolves(self):
        url = reverse('album-edit-one',  args=[18])
        self.assertEquals(resolve(url).func, views.edit_album_form_view)

    def test_api_root_url_resolves(self):
        url = reverse('api-root')
        self.assertEquals(resolve(url).func.view_class, api_views.APIRootView)

    def test_albums_api_url_resolves(self):
        url = reverse('api-album-list')
        self.assertEquals(resolve(url).func.view_class, api_views.AlbumListApiView)

    def test_get_single_album_api_url_resolves(self):
        url = reverse('api-album-list-one', args=[7])
        self.assertEquals(resolve(url).func.view_class, api_views.AlbumListDetailedApiView)

    def test_songs_api_url_resolves(self):
        url = reverse('api-song-list')
        self.assertEquals(resolve(url).func.view_class, api_views.SongListApiView)

    def test_get_single_album_api_url_resolves(self):
        url = reverse('api-song-list-one', args=[2])
        self.assertEquals(resolve(url).func.view_class, api_views.SongListDetailedApiView)

    def test_tracklist_api_url_resolves(self):
        url = reverse('api-tracklist-list')
        self.assertEquals(resolve(url).func.view_class, api_views.TracklistListApiView)

    def test_get_single_tracklist_api_url_resolves(self):
        url = reverse('api-tracklist-list-one', args=[9])
        self.assertEquals(resolve(url).func.view_class, api_views.TracklistListDetailedApiView)


class TestModelsAndValidation(TestCase):

    def setUp(self):
        setup_model_data()
        
    def test_album_defualt_image(self):
        album = Album.objects.get(title="Biggest Hits Compilation")
        self.assertEqual(album.cover_image.url, "/media/no_cover.jpg")

    def test_album_enum(self):
        album1 = Album.objects.get(title="Biggest Hits Compilation")
        album2 = Album.objects.get(title="Music for Cats")
        self.assertEqual(album1.get_format_display(), "Digital download")
        self.assertEqual(album2.get_format_display(), "Vinyl")

    def test_unique_album_constraint(self):
        with self.assertRaises(IntegrityError):
            Album.objects.create(
                cover_image = "no_cover.jpg",
                title = "Music for Cats",
                artist = "MyCatMusicCo",
                description = "Your cats will enjoy this",
                price = 350,
                format = "VL",
                release_date = "2023-06-09"
                )


    def test_album_tracks_relation_and_ordering(self):
        album1 = Album.objects.get(title="Biggest Hits Compilation")
        album2 = Album.objects.get(title="Music for Cats")
        self.assertEqual(album1.tracks.all()[0], Song.objects.get(title = "its too loud"))

        album2_songs = [
            Song.objects.get(title = "Snoozing all day"),
            Song.objects.get(title = "My bowl is empty (again) (sad version)"),
            Song.objects.get(title = "Running without a care at 4am"),  
        ]
        #this also tests position is working correctly
        for i, track in enumerate(album2.ordered_tracks()):
            self.assertEqual(track, album2_songs[i])

    def test_unique_song_in_album_constraint(self):
        with self.assertRaises(IntegrityError):
            tracklist = AlbumTracklistItem.objects.create(
                album = Album.objects.get(title = "Music for Cats"),
                song = Song.objects.get(title = "My bowl is empty (again) (sad version)")
            )

    def test_album_date_validation(self):
        album =  Album.objects.create(
            cover_image = "my-red-house.png",
            title = "My Red House",
            description = "The soulful audio experience from Agnes Merrello",
            artist = "Agnes Merrello",
            price = 3.99,
            format = "CD",
            release_date = timezone.now().date() + timedelta(days=3 * 365 + 10)
        )
        
        self.assertRaises(ValidationError, album.full_clean)

    def test_album_price_validation(self):
        album1 =  Album.objects.create(
            cover_image = "my-red-house.png",
            title = "My Red House",
            description = "The soulful audio experience from Agnes Merrello",
            artist = "Agnes Merrello",
            price = -10,
            format = "CD",
            release_date = "2023-06-06"
        )

        album2 =  Album.objects.create(
            cover_image = "my-red-house.png",
            title = "My Red House 2",
            description = "The soulful audio experience from Agnes Merrello",
            artist = "Agnes Merrello",
            price = 1000,
            format = "CD",
            release_date = "2023-06-06"
        )

        
        self.assertRaises(ValidationError, album1.full_clean)
        self.assertRaises(ValidationError, album2.full_clean)

    def test_song_length_validation(self):
        song = Song.objects.create(title = "My bowl is empty (again) (sad version)", length = 9)
        self.assertRaises(ValidationError, song.full_clean)


class TestViewsWithEditorPermission(TestCase):
    def setUp(self):
        self.user_with_editor_permission = User.objects.create_user(username='editor', password='pass')
        self.user_with_editor_permission.save()
        self.user_with_editor_permission.user_permissions.add(Permission.objects.get(codename='editor'))
        self.user_with_editor_permission.save()
        self.editor = MusicManagerUser.objects.create(user=self.user_with_editor_permission, display_name="Editor Music Manager")
        self.editor.save()

        setup_model_data()

        self.album1 = Album.objects.get(title="Biggest Hits Compilation")
        self.album2 = Album.objects.get(title="Music for Cats")
        self.song = Song.objects.get(title = "its too loud")

    def test_editor_can_access_albums_view(self):
        self.client.login(username='editor', password='pass')
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "label_music_manager/album_view.html")

    def test_editor_can_access_single_albums_view(self):
        self.client.login(username='editor', password='pass')
        response = self.client.get(reverse('album-list-one', kwargs={'albumID': self.album1.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "label_music_manager/single_album.html")

    def test_editor_can_access_new_album_form(self):
        self.client.login(username='editor', password='pass')
        response = self.client.get(reverse('album-new'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "label_music_manager/create_view.html")
        
    def test_editor_can_create_new_album(self):
        self.client.login(username='editor', password='pass')

        form_data = {
            'title': 'New Album',
            'description': 'Test Description',
            'artist': "new artist",
            'price': '9.99',
            'format': 'CD',
            'release_date': '2024-11-28',
            'tracks': [self.song.id]
        }
        response = self.client.post(reverse('album-create'), data=form_data)

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('index'))

        self.assertTrue(Album.objects.filter(title='New Album').exists())

    def test_editor_can_access_edit_album_form(self):
        self.client.login(username='editor', password='pass')
        response = self.client.get(reverse('album-edit-one', kwargs={'albumID': self.album1.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "label_music_manager/edit_view.html")

    def test_editor_can_edit_album(self):
        self.client.login(username='editor', password='pass')

        form_data = {
            'title': 'Biggest Hits Compilation - edited',
            'description': 'now there is a description',
            'artist': 'Songster',
            'price': 1.99,
            'format': 'DD',
            'release_date': '2023-06-06',
            'tracks': [self.song.id]
        }

        response = self.client.post(reverse('album-list-one', kwargs={'albumID': self.album1.id}), data=form_data)
        self.assertEqual(response.status_code, 302)
        self.album1.refresh_from_db()
        self.assertRedirects(response, reverse('album-list-one', kwargs={'albumID': self.album1.id, 'slug': self.album1.slug}))
        self.assertEqual(self.album1.title, 'Biggest Hits Compilation - edited')

    def test_editor_can_access_delete_album_confirmation(self):
        self.client.login(username='editor', password='pass')
        response = self.client.get(reverse('album-delete-one', kwargs={'albumID': self.album2.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "label_music_manager/delete_confirm.html")

    def test_editor_can_delete_album(self):
        self.client.login(username='editor', password='pass')

        response = self.client.post(reverse('album-delete-one', kwargs={'albumID': self.album2.id}))

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('index'))

        self.assertFalse(Album.objects.filter(title='Music for Cats').exists())

class TestViewsWithArtistPermission(TestCase):
    def setUp(self):
        self.user_with_artist_permission = User.objects.create_user(username='artist', password='pass')
        self.user_with_artist_permission.save()
        self.user_with_artist_permission.user_permissions.add(Permission.objects.get(codename='artist'))
        self.user_with_artist_permission.save()
        self.artist = MusicManagerUser.objects.create(user=self.user_with_artist_permission, display_name="MyCatMusicCo")
        self.artist.save()

        setup_model_data()

        self.album1 = Album.objects.get(title="Biggest Hits Compilation")
        self.album2 = Album.objects.get(title="Music for Cats")
        self.song1 = Song.objects.get(title = "its too loud")
        self.song2 = Song.objects.get(title = "Snoozing all day")

    def test_artist_can_access_albums_view(self):
        self.client.login(username='artist', password='pass')
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "label_music_manager/album_view.html")

    def test_artist_can_access_single_albums_view(self):
        self.client.login(username='artist', password='pass')
        response = self.client.get(reverse('album-list-one', kwargs={'albumID': self.album1.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "label_music_manager/single_album.html")

    def test_artist_cannot_access_new_album_form(self):
        self.client.login(username='artist', password='pass')
        response = self.client.get(reverse('album-new'))
        self.assertEqual(response.status_code, 403)
        
    def test_artist_cannot_create_new_album(self):
        self.client.login(username='artist', password='pass')

        form_data = {
            'title': 'New Album',
            'description': 'Test Description',
            'artist': "new artist",
            'price': '9.99',
            'format': 'DD',
            'release_date': '2024-11-28',
            'tracks': [self.song1.id]
        }
        response = self.client.post(reverse('album-create'), data=form_data)

        self.assertEqual(response.status_code, 403)

        self.assertFalse(Album.objects.filter(title='New Album').exists())

    def test_artist_cannot_access_edit_album_form_that_is_not_theirs(self):
        self.client.login(username='artist', password='pass')
        response = self.client.get(reverse('album-edit-one', kwargs={'albumID': self.album1.id}))
        self.assertEqual(response.status_code, 403)

    def test_artist_cannot_edit_album_that_is_not_theirs(self):
        self.client.login(username='artist', password='pass')

        form_data = {
            'title': 'Biggest Hits Compilation - edited',
            'description': 'now there is a description',
            'artist': 'Songster',
            'price': 1.99,
            'format': 'DD',
            'release_date': '2023-06-06',
            'tracks': [self.song1.id]
        }
        response = self.client.post(reverse('album-list-one', kwargs={'albumID': self.album1.id}), data=form_data)

        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.album1.title, 'Biggest Hits Compilation')


    def test_artist_can_access_edit_album_form_that_is_theirs(self):
        self.client.login(username='artist', password='pass')
        response = self.client.get(reverse('album-edit-one', kwargs={'albumID': self.album2.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "label_music_manager/edit_view.html")

    def test_artist_can_edit_album_that_is_theirs(self):
        self.client.login(username='artist', password='pass')

        form_data = {
            'title': 'Music for Cats - edited',
            'description': 'your cats will enjoy',
            'artist': 'MyCatMusicCo',
            'price': 1.99,
            'format': 'DD',
            'release_date': '2023-06-06',
            'tracks': [self.song2.id]
        }
        response = self.client.post(reverse('album-list-one', kwargs={'albumID': self.album2.id}), data=form_data)

        response = self.client.post(reverse('album-list-one', kwargs={'albumID': self.album2.id}), data=form_data)
        self.assertEqual(response.status_code, 302)
        self.album2.refresh_from_db()
        self.assertRedirects(response, reverse('album-list-one', kwargs={'albumID': self.album2.id, 'slug': self.album2.slug}))
        self.assertEqual(self.album2.title, 'Music for Cats - edited')

    def test_artist_can_access_delete_album_confirmation(self):
        self.client.login(username='artist', password='pass')
        response = self.client.get(reverse('album-delete-one', kwargs={'albumID': self.album2.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "label_music_manager/delete_confirm.html")

    def test_artist_cannot_delete_album(self):
        self.client.login(username='artist', password='pass')

        response = self.client.post(reverse('album-delete-one', kwargs={'albumID': self.album2.id}))

        self.assertEqual(response.status_code, 403)
        self.assertTrue(Album.objects.filter(title='Music for Cats').exists())

class TestViewsWithViewerPermission(TestCase):
    def setUp(self):
        self.user_with_viewer_permission = User.objects.create_user(username='viewer', password='pass')
        self.user_with_viewer_permission.save()
        self.user_with_viewer_permission.user_permissions.add(Permission.objects.get(codename='viewer'))
        self.user_with_viewer_permission.save()
        self.viewer = MusicManagerUser.objects.create(user=self.user_with_viewer_permission, display_name="MyCatMusicCo")
        self.viewer.save()

        setup_model_data()

        self.album1 = Album.objects.get(title="Biggest Hits Compilation")
        self.album2 = Album.objects.get(title="Music for Cats")
        self.song1 = Song.objects.get(title = "its too loud")

    def test_viewer_can_access_albums_view(self):
        self.client.login(username='viewer', password='pass')
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "label_music_manager/album_view.html")

    def test_viewer_can_access_single_albums_view(self):
        self.client.login(username='viewer', password='pass')
        response = self.client.get(reverse('album-list-one', kwargs={'albumID': self.album1.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "label_music_manager/single_album.html")

    def test_viewer_cannot_access_new_album_form(self):
        self.client.login(username='viewer', password='pass')
        response = self.client.get(reverse('album-new'))
        self.assertEqual(response.status_code, 403)
        
    def test_viewer_cannot_create_new_album(self):
        self.client.login(username='viewer', password='pass')

        form_data = {
            'title': 'New Album',
            'description': 'Test Description',
            'artist': "new artist",
            'price': '9.99',
            'format': 'DD',
            'release_date': '2024-11-28',
            'tracks': [self.song1.id]
        }
        response = self.client.post(reverse('album-create'), data=form_data)

        self.assertEqual(response.status_code, 403)

        self.assertFalse(Album.objects.filter(title='New Album').exists())

    def test_viewer_cannot_access_edit_album_form(self):
        self.client.login(username='viewer', password='pass')
        response = self.client.get(reverse('album-edit-one', kwargs={'albumID': self.album1.id}))
        self.assertEqual(response.status_code, 403)

    def test_viewer_cannot_edit_album(self):
        self.client.login(username='viewer', password='pass')

        form_data = {
            'title': 'Biggest Hits Compilation - edited',
            'description': 'now there is a description',
            'artist': 'Songster',
            'price': 1.99,
            'format': 'DD',
            'release_date': '2023-06-06',
            'tracks': [self.song1.id]
        }
        response = self.client.post(reverse('album-list-one', kwargs={'albumID': self.album1.id}), data=form_data)

        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.album1.title, 'Biggest Hits Compilation')

    def test_viewer_cannot_access_delete_album_confirmation(self):
        self.client.login(username='viewer', password='pass')
        response = self.client.get(reverse('album-delete-one', kwargs={'albumID': self.album2.id}))
        self.assertEqual(response.status_code, 403)

    def test_viewer_cannot_delete_album(self):
        self.client.login(username='viewer', password='pass')

        response = self.client.post(reverse('album-delete-one', kwargs={'albumID': self.album2.id}))

        self.assertEqual(response.status_code, 403)
        self.assertTrue(Album.objects.filter(title='Music for Cats').exists())


class TestViewsAsUnauthenticatedUser(TestCase):
    def setUp(self):
        setup_model_data()

        self.album1 = Album.objects.get(title="Biggest Hits Compilation")
        self.album2 = Album.objects.get(title="Music for Cats")
        self.song1 = Song.objects.get(title = "its too loud")

    def test_unauthenticated_user_can_access_albums_view(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "label_music_manager/album_view.html")

    def test_unauthenticated_user_can_access_single_albums_view(self):
        response = self.client.get(reverse('album-list-one', kwargs={'albumID': self.album1.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "label_music_manager/single_album.html")

    def test_unauthenticated_user_cannot_access_new_album_form(self):
        response = self.client.get(reverse('album-new'))
        self.assertEqual(response.status_code, 403)
        
    def test_unauthenticated_user_cannot_create_new_album(self):

        form_data = {
            'title': 'New Album',
            'description': 'Test Description',
            'artist': "new artist",
            'price': '9.99',
            'format': 'DD',
            'release_date': '2024-11-28',
            'tracks': [self.song1.id]
        }
        response = self.client.post(reverse('album-create'), data=form_data)

        self.assertEqual(response.status_code, 403)

        self.assertFalse(Album.objects.filter(title='New Album').exists())

    def test_unauthenticated_user_cannot_access_edit_album_form(self):
        response = self.client.get(reverse('album-edit-one', kwargs={'albumID': self.album1.id}))
        self.assertEqual(response.status_code, 403)

    def test_unauthenticated_user_cannot_edit_album(self):

        form_data = {
            'title': 'Biggest Hits Compilation - edited',
            'description': 'now there is a description',
            'artist': 'Songster',
            'price': 1.99,
            'format': 'DD',
            'release_date': '2023-06-06',
            'tracks': [self.song1.id]
        }
        response = self.client.post(reverse('album-list-one', kwargs={'albumID': self.album1.id}), data=form_data)

        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.album1.title, 'Biggest Hits Compilation')

    def test_unauthenticated_user_cannot_access_delete_album_confirmation(self):
        response = self.client.get(reverse('album-delete-one', kwargs={'albumID': self.album2.id}))
        self.assertEqual(response.status_code, 403)

    def test_unauthenticated_user_cannot_delete_album(self):
        response = self.client.post(reverse('album-delete-one', kwargs={'albumID': self.album2.id}))

        self.assertEqual(response.status_code, 403)
        self.assertTrue(Album.objects.filter(title='Music for Cats').exists())


class TestAlbumForm(TestCase):
        
        def test_album_form_with_valid_data(self):

            form = AlbumForm(data={
            'title': 'Biggest Hits Compilation - edited',
            'description': 'now there is a description',
            'artist': 'Songster',
            'price': 1.99,
            'format': 'DD',
            'release_date': '2023-06-06',
            'tracks': []
            })

            self.assertTrue(form.is_valid())

        def test_album_form_with_no_data(self):
            form = AlbumForm(data={})

            self.assertFalse(form.is_valid())

        def test_album_form_with_invalid_date(self):

            form = AlbumForm(data={
            'title': 'Biggest Hits Compilation - edited',
            'description': 'now there is a description',
            'artist': 'Songster',
            'price': 1.99,
            'format': 'DD',
            'release_date': '2029-06-06',
            'tracks': []
            })

            self.assertFalse(form.is_valid())

        def test_album_form_with_invalid_price(self):

            form = AlbumForm(data={
            'title': 'Biggest Hits Compilation - edited',
            'description': 'now there is a description',
            'artist': 'Songster',
            'price': 5000000,
            'format': 'DD',
            'release_date': '2029-06-06',
            'tracks': []
            })

            self.assertFalse(form.is_valid())

        def test_album_form_with_bad_formatted_data(self):

            form = AlbumForm(data={
            'title': 'Biggest Hits Compilation - edited',
            'description': 'now there is a description',
            'artist': 'Songster',
            'price': 'price string',
            'format': 'not an enum',
            'release_date': 'not a date',
            'tracks': []
            })

            self.assertFalse(form.is_valid())

class TestApiListView(TestCase):
            
    def setUp(self):
        setup_model_data()

    def test_get_albums(self):
        response = self.client.get(reverse('api-album-list'), HTTP_ACCEPT='application/json')
        expected_response = [
    {
        "id": 1,
        "url": "http://testserver/api/albums/1",
        "cover_image": "http://testserver/media/no_cover.jpg",
        "title": "Biggest Hits Compilation",
        "description": None,
        "artist": "Songster",
        "price": 1.99,
        "format": "DD",
        "tracks": [
            {
                "id": 1,
                "url": "http://testserver/api/songs/1",
                "title": "its too loud",
                "length": 294
            }
        ],
        "release_date": "2023-06-06",
        "release_year": 2023,
        "description_short": None,
        "total_playtime": 294
    },
    {
        "id": 2,
        "url": "http://testserver/api/albums/2",
        "cover_image": "http://testserver/media/music-for-cats.png",
        "title": "Music for Cats",
        "description": "Your cats will enjoy",
        "artist": "MyCatMusicCo",
        "price": 35.0,
        "format": "VL",
        "tracks": [
            {
                "id": 3,
                "url": "http://testserver/api/songs/3",
                "title": "Snoozing all day",
                "length": 1505
            },
            {
                "id": 4,
                "url": "http://testserver/api/songs/4",
                "title": "My bowl is empty (again) (sad version)",
                "length": 340
            },
            {
                "id": 2,
                "url": "http://testserver/api/songs/2",
                "title": "Running without a care at 4am",
                "length": 1000
            }
        ],
        "release_date": "2023-06-06",
        "release_year": 2023,
        "description_short": "Your cats will enjoy",
        "total_playtime": 2845
    }
]
        
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 200)

    def test_get_songs(self):
        response = self.client.get(reverse('api-song-list'), HTTP_ACCEPT='application/json')
        expected_response = [
    {
        "id": 1,
        "url": "http://testserver/api/songs/1",
        "title": "its too loud",
        "length": 294
    },
    {
        "id": 2,
        "url": "http://testserver/api/songs/2",
        "title": "Running without a care at 4am",
        "length": 1000
    },
    {
        "id": 3,
        "url": "http://testserver/api/songs/3",
        "title": "Snoozing all day",
        "length": 1505
    },
    {
        "id": 4,
        "url": "http://testserver/api/songs/4",
        "title": "My bowl is empty (again) (sad version)",
        "length": 340
    }
]
        
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 200)


    def test_get_tracklists(self):
        response = self.client.get(reverse('api-tracklist-list'), HTTP_ACCEPT='application/json')
        expected_response = [
    {
        "id": 1,
        "url": "http://testserver/api/tracklists/1",
        "album": 1,
        "song": 1,
        "position": None
    },
    {
        "id": 3,
        "url": "http://testserver/api/tracklists/3",
        "album": 2,
        "song": 3,
        "position": 1
    },
    {
        "id": 4,
        "url": "http://testserver/api/tracklists/4",
        "album": 2,
        "song": 4,
        "position": 2
    },
    {
        "id": 2,
        "url": "http://testserver/api/tracklists/2",
        "album": 2,
        "song": 2,
        "position": 3
    }
]
        
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 200)


    def test_post_single_album(self):

        json_data = {
            "title": "Biggest Hits Compilation2",
            "description": "now there is a description",
            "artist": "Songster",
            "price": 1.99,
            "format": "DD",
            "release_date": "2023-06-06"
        }
        response = self.client.post(reverse('api-album-list'), data=json.dumps(json_data), content_type='application/json')
        self.assertEqual(response.status_code, 201)

    def test_post_multiple_albums(self):

        json_data = {"Albums":[
    {
        "title": "Dripping Stereo (Deluxe Edition)2",
        "description": "A great album.",
        "artist": "Jonathan Rocs",
        "price": 5,
        "format": "VL",
        "release_date": "2023-06-06"
    },
    {
        "title": "Music for Cats2",
        "description": "Your cats will enjoy",
        "artist": "MyCatMusicCo",
        "price": 35,
        "format": "DD",
        "release_date": "2023-06-06"
    }
]
}
        response = self.client.post(reverse('api-album-list'), data=json.dumps(json_data), content_type='application/json')
        self.assertEqual(response.status_code, 201)


    def test_post_single_song(self):

        json_data = {
            "title": "its too loud 2",
            "length": 294
        }
        response = self.client.post(reverse('api-song-list'), data=json.dumps(json_data), content_type='application/json')
        self.assertEqual(response.status_code, 201)

    def test_post_multiple_songs(self):

        json_data = {"Songs":[
    {
        "title": "Running without a care at 4am2",
        "length": 1000
    },
    {
        "title": "Snoozing all day2",
        "length": 1505
    }
]
}
        response = self.client.post(reverse('api-song-list'), data=json.dumps(json_data), content_type='application/json')
        self.assertEqual(response.status_code, 201)

    def test_post_single_tracklist(self):

        json_data = {
        "album": 1,
        "song": 2,
        "position": None
    }
        response = self.client.post(reverse('api-tracklist-list'), data=json.dumps(json_data), content_type='application/json')
        self.assertEqual(response.status_code, 201)

    def test_post_multiple_tracklists(self):

        json_data = {"Tracklists":[
{
        "album": 1,
        "song": 3,
        "position": None
    },
{
        "album": 1,
        "song": 4,
        "position": None
    }
]
}
        response = self.client.post(reverse('api-tracklist-list'), data=json.dumps(json_data), content_type='application/json')
        self.assertEqual(response.status_code, 201)

    def test_post_invalid_album(self):

        json_data = {
            "title": "Biggest Hits Compilation3",
            "description": "now there is a description",
            "artist": "Songster",
            "price": 99999,
            "format": "DD",
            "release_date": "2023-06-06"
        }
        response = self.client.post(reverse('api-album-list'), data=json.dumps(json_data), content_type='application/json')
        self.assertEqual(response.status_code, 400)

    def test_post_invalid_song(self):

        json_data = {
            "title": "its too loud3",
            "length": 2
        }
        response = self.client.post(reverse('api-song-list'), data=json.dumps(json_data), content_type='application/json')
        self.assertEqual(response.status_code, 400)


class TestApiDetailedView(TestCase):

    def setUp(self):
        setup_model_data()

    def test_get_album(self):
        response = self.client.get(reverse('api-album-list-one', kwargs={'albumID': 1}), HTTP_ACCEPT='application/json')
        expected_response = {
        "id": 1,
        "url": "http://testserver/api/albums/1",
        "cover_image": "http://testserver/media/no_cover.jpg",
        "title": "Biggest Hits Compilation",
        "description": None,
        "artist": "Songster",
        "price": 1.99,
        "format": "DD",
        "tracks": [
            {
                "id": 1,
                "url": "http://testserver/api/songs/1",
                "title": "its too loud",
                "length": 294
            }
        ],
        "release_date": "2023-06-06",
        "release_year": 2023,
        "description_short": None,
        "total_playtime": 294
    }
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 200)

    def test_put_album(self):

        json_data =     {
        "title": "Biggest Hits Compilation - edited",
        "description": "new description",
        "artist": "Songster",
        "price": 1.99,
        "format": "DD",
        "release_date": "2023-06-06"
    }
        response = self.client.put(reverse('api-album-list-one', kwargs={'albumID': 1}), data=json.dumps(json_data), content_type='application/json')
        self.assertEqual(response.status_code, 201)

        #test the album has actually updated
        response = self.client.get(reverse('api-album-list-one', kwargs={'albumID': 1}), HTTP_ACCEPT='application/json')
        expected_response = {
        "id": 1,
        "url": "http://testserver/api/albums/1",
        "cover_image": "http://testserver/media/no_cover.jpg",
        "title": "Biggest Hits Compilation - edited",
        "description": "new description",
        "artist": "Songster",
        "price": 1.99,
        "format": "DD",
        "tracks": [
            {
                "id": 1,
                "url": "http://testserver/api/songs/1",
                "title": "its too loud",
                "length": 294
            }
        ],
        "release_date": "2023-06-06",
        "release_year": 2023,
        "description_short": "new description",
        "total_playtime": 294
    }
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 200)

    def test_patch_album(self):

        json_data =     {
        "title": "Music for Cats - edited"
    }
        response = self.client.patch(reverse('api-album-list-one', kwargs={'albumID': 2}), data=json.dumps(json_data), content_type='application/json')
        self.assertEqual(response.status_code, 201)

        #test the album has actually updated
        response = self.client.get(reverse('api-album-list-one', kwargs={'albumID': 2}), HTTP_ACCEPT='application/json')
        expected_response =   {      
        "id": 2,
        "url": "http://testserver/api/albums/2",
        "cover_image": "http://testserver/media/music-for-cats.png",
        "title": "Music for Cats - edited",
        "description": "Your cats will enjoy",
        "artist": "MyCatMusicCo",
        "price": 35.0,
        "format": "VL",
        "tracks": [
            {
                "id": 3,
                "url": "http://testserver/api/songs/3",
                "title": "Snoozing all day",
                "length": 1505
            },
            {
                "id": 4,
                "url": "http://testserver/api/songs/4",
                "title": "My bowl is empty (again) (sad version)",
                "length": 340
            },
            {
                "id": 2,
                "url": "http://testserver/api/songs/2",
                "title": "Running without a care at 4am",
                "length": 1000
            }
        ],
        "release_date": "2023-06-06",
        "release_year": 2023,
        "description_short": "Your cats will enjoy",
        "total_playtime": 2845
    }
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 200)


    def test_delete_album(self):

        response = self.client.delete(reverse('api-album-list-one', kwargs={'albumID': 1}))
        self.assertEqual(response.status_code, 200)

        response = self.client.get(reverse('api-album-list-one', kwargs={'albumID': 1}))
        self.assertEqual(response.status_code, 404)

    def test_get_song(self):
        response = self.client.get(reverse('api-song-list-one', kwargs={'songID': 1}), HTTP_ACCEPT='application/json')
        expected_response =     {
        "id": 1,
        "url": "http://testserver/api/songs/1",
        "title": "its too loud",
        "length": 294
    }
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 200)

    def test_put_song(self):

        json_data =     {
        "title": "its too loud - edited",
        "length": 294
    }
        response = self.client.put(reverse('api-song-list-one', kwargs={'songID': 1}), data=json.dumps(json_data), content_type='application/json')
        self.assertEqual(response.status_code, 201)

        #test the song has actually updated
        response = self.client.get(reverse('api-song-list-one', kwargs={'songID': 1}), HTTP_ACCEPT='application/json')
        expected_response = {
        "id": 1,
        "url": "http://testserver/api/songs/1",
        "title": "its too loud - edited",
        "length": 294
    }
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 200)

    def test_patch_song(self):

        json_data =     {
        "title": "Running without a care at 4am - edited"
    }
        response = self.client.patch(reverse('api-song-list-one', kwargs={'songID': 2}), data=json.dumps(json_data), content_type='application/json')
        self.assertEqual(response.status_code, 201)

        #test the song has actually updated
        response = self.client.get(reverse('api-song-list-one', kwargs={'songID': 2}), HTTP_ACCEPT='application/json')
        expected_response =   {
        "id": 2,
        "url": "http://testserver/api/songs/2",
        "title": "Running without a care at 4am - edited",
        "length": 1000
    }
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 200)


    def test_delete_song(self):

        response = self.client.delete(reverse('api-song-list-one', kwargs={'songID': 1}))
        self.assertEqual(response.status_code, 200)

        response = self.client.get(reverse('api-song-list-one', kwargs={'songID': 1}))
        self.assertEqual(response.status_code, 404)

    def test_get_tracklist(self):
        response = self.client.get(reverse('api-tracklist-list-one', kwargs={'tracklistID': 1}), HTTP_ACCEPT='application/json')
        expected_response =  {
        "id": 1,
        "url": "http://testserver/api/tracklists/1",
        "album": 1,
        "song": 1,
        "position": None
        }
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 200)

    def test_put_tracklist(self):

        json_data = {
        "id": 1,
        "url": "http://testserver/api/tracklists/1",
        "album": 1,
        "song": 1,
        "position": 1
        }

        response = self.client.put(reverse('api-tracklist-list-one', kwargs={'tracklistID': 1}), data=json.dumps(json_data), content_type='application/json')
        self.assertEqual(response.status_code, 201)

        #test the tracklist has actually updated
        response = self.client.get(reverse('api-tracklist-list-one', kwargs={'tracklistID': 1}), HTTP_ACCEPT='application/json')
        expected_response = {
        "id": 1,
        "url": "http://testserver/api/tracklists/1",
        "album": 1,
        "song": 1,
        "position": 1
        }
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 200)

    def test_patch_tracklist(self):

        json_data =     {
        "album": 1
    }
        response = self.client.patch(reverse('api-tracklist-list-one', kwargs={'tracklistID': 2}), data=json.dumps(json_data), content_type='application/json')
        self.assertEqual(response.status_code, 201)

        #test the tracklist has actually updated
        response = self.client.get(reverse('api-tracklist-list-one', kwargs={'tracklistID': 2}), HTTP_ACCEPT='application/json')
        expected_response =       {
        "id": 2,
        "url": "http://testserver/api/tracklists/2",
        "album": 1,
        "song": 2,
        "position": 3
    }
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 200)


    def test_delete_tracklist(self):

        response = self.client.delete(reverse('api-tracklist-list-one', kwargs={'tracklistID': 1}))
        self.assertEqual(response.status_code, 200)

        response = self.client.get(reverse('api-tracklist-list-one', kwargs={'tracklistID': 1}))
        self.assertEqual(response.status_code, 404)





        

