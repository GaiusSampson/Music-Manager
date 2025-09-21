# Seeding carries no marks but may help you write your tests
from django.core.management.base import BaseCommand, CommandError
from label_music_manager.models import Album, Song, AlbumTracklistItem, User, MusicManagerUser, Permission


class Command(BaseCommand):
    help = 'Insert sample data into database for tests'

    def handle(self, *args, **options):
        AlbumTracklistItem.objects.all().delete()
        Album.objects.all().delete()
        Song.objects.all().delete()

        Album.objects.create(
            title = "Biggest Hits Compilation",
            artist = "Songster",
            price = 1.99,
            format = "DD",
            release_date = "2023-11-08"
            )
        Album.objects.create(
            cover_image = "music-for-cats.png",
            title = "Music for Cats",
            artist = "MyCatMusicCo",
            description = "Your cats will enjoy",
            price = 35,
            format = "DD",
            release_date = "2023-06-06"
            )
        
        Album.objects.create(
            cover_image = "dripping-stereo.png",
            title = "Dripping Stereo (Deluxe Edition)",
            artist = "Jonathan Rocs",
            description = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Maecenas quis ullamcorper magna. Lorem ipsum dolor sit amet, consectetur adipiscing elit. Nunc malesuada elit ut fringilla blandit. Curabitur augue dui, gravida sit amet orci sit amet, malesuada sodales purus. Donec ut ipsum tristique, viverra dolor ac, vehicula massa. Integer convallis arcu quis nibh auctor, a mollis neque vestibulum. Donec eget tincidunt urna, sed commodo purus. Class aptent taciti sociosqu ad litora torquent per conubia nostra, per inceptos himenaeos. Pellentesque id faucibus sem. Vivamus cursus turpis fermentum arcu luctus mattis. Vivamus ut consequat mauris. Cras malesuada libero eget malesuada posuere. Fusce felis arcu, volutpat vel blandit condimentum, mattis ut dui. Vestibulum felis odio, lobortis et massa blandit, consequat pretium ipsum. Vivamus sit amet tortor in quam placerat accumsan nec hendrerit ex. Sed fringilla velit et leo convallis varius. Cras tristique sapien in risus luctus, non cursus odio tincidunt. Suspendisse congue justo at sem porta, ac auctor nisi tincidunt. Nulla ullamcorper scelerisque nibh, quis interdum massa rhoncus at. Aliquam volutpat, lacus ac posuere sodales, ante odio gravida dolor, a interdum purus felis at lacus. Donec sed enim eget odio dignissim mollis. Phasellus dolor urna, varius vitae elit sed, laoreet gravida tortor. Donec vitae felis vestibulum, egestas felis id, pulvinar urna. Aliquam pretium mattis urna in ullamcorper. Proin tristique neque a odio scelerisque, in gravida diam feugiat. Cras malesuada finibus libero, at fringilla diam maximus a. Aenean auctor massa a aliquet luctus. Sed faucibus sodales ex, ac faucibus ligula imperdiet eget.",
            price = 5,
            format = "VL",
            release_date = "2024-09-06"
            )
        
        Album.objects.create(
            cover_image = "sealife.png",
            title = "sealife part II reprise EP",
            artist = "Tom Turle and Friends",
            price = 0,
            format = "DD",
            release_date = "2023-06-06"
            )
        
        Album.objects.create(
            title = "bonus1",
            artist = "No one",
            price = 0,
            format = "DD",
            release_date = "2023-06-06"
            )
        
        Album.objects.create(
            title = "bonus2",
            artist = "No one",
            price = 0,
            format = "DD",
            release_date = "2023-06-06"
            )
        
        Album.objects.create(
            title = "bonus3",
            artist = "No one",
            price = 0,
            format = "DD",
            release_date = "2023-06-06"
            )
        
        Album.objects.create(
            title = "bonus4",
            artist = "No one",
            price = 0,
            format = "DD",
            release_date = "2023-06-06"
            )
        
        Song.objects.create(title = "its too loud", length = 294)
        Song.objects.create(title = "Running without a care at 4am", length = 1000)
        Song.objects.create(title = "Snoozing all day", length = 1505)
        Song.objects.create(title = "My bowl is empty (again) (sad version)", length = 340)
        Song.objects.create(title = "THE HEARTH AND HOME", length = 182)
        Song.objects.create(title = "LEAKY ROOF", length = 189)
        Song.objects.create(title = "oh its actually fine", length = 99999)
        Song.objects.create(title = "nope too loud", length = 127)

        AlbumTracklistItem.objects.create(
            album = Album.objects.get(title = "Biggest Hits Compilation"),
            song = Song.objects.get(title = "its too loud")
            )
        
        AlbumTracklistItem.objects.create(
            album = Album.objects.get(title = "Biggest Hits Compilation"),
            song = Song.objects.get(title = "THE HEARTH AND HOME")
            )
        
        AlbumTracklistItem.objects.create(
            album = Album.objects.get(title = "Biggest Hits Compilation"),
            song = Song.objects.get(title = "LEAKY ROOF")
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
        
        AlbumTracklistItem.objects.create(
            album = Album.objects.get(title = "Dripping Stereo (Deluxe Edition)"),
            song = Song.objects.get(title = "its too loud")
            )
        
        AlbumTracklistItem.objects.create(
            album = Album.objects.get(title = "Dripping Stereo (Deluxe Edition)"),
            song = Song.objects.get(title = "oh its actually fine")
            )
        
        AlbumTracklistItem.objects.create(
            album = Album.objects.get(title = "Dripping Stereo (Deluxe Edition)"),
            song = Song.objects.get(title = "nope too loud")
            )
        
        print('Sample data added to database')

        MusicManagerUser.objects.all().delete()
        User.objects.all().delete()

        self.user_with_editor_permission = User.objects.create_user(username='editor', password='pass')
        self.user_with_editor_permission.save()
        self.user_with_editor_permission.user_permissions.add(Permission.objects.get(codename='editor'))
        self.user_with_editor_permission.save()
        self.editor = MusicManagerUser.objects.create(user=self.user_with_editor_permission, display_name="Editor Music Manager")
        self.editor.save()


        self.user_with_artist_permission = User.objects.create_user(username='artist', password='pass')
        self.user_with_artist_permission.save()
        self.user_with_artist_permission.user_permissions.add(Permission.objects.get(codename='artist'))
        self.user_with_artist_permission.save()
        self.artist = MusicManagerUser.objects.create(user=self.user_with_artist_permission, display_name="MyCatMusicCo")
        self.artist.save()

        self.user_with_viewer_permission = User.objects.create_user(username='viewer', password='pass')
        self.user_with_viewer_permission.save()
        self.user_with_viewer_permission.user_permissions.add(Permission.objects.get(codename='viewer'))
        self.user_with_viewer_permission.save()
        self.viewer = MusicManagerUser.objects.create(user=self.user_with_viewer_permission, display_name="MyCatMusicCo")
        self.viewer.save()

        print("sample users added to the database")
        print("the tests do not rely on this data, it is just a sample and can be deleted")
        
        
