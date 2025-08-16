# Use this file to specify your subapp's routes
from . import api_views
from django.urls import path, include
from . import views

urlpatterns = [
    path('api/', api_views.APIRootView.as_view(), name='api-root'),
    path('api/albums/', api_views.AlbumListApiView.as_view(), name='api-album-list'),
    path('api/albums/<int:albumID>', api_views.AlbumListDetailedApiView.as_view(), name='api-album-list-one'),
    path('api/songs/', api_views.SongListApiView.as_view(), name='api-song-list'),
    path('api/songs/<int:songID>', api_views.SongListDetailedApiView.as_view(), name='api-song-list-one'),
    path('api/tracklists/', api_views.TracklistListApiView.as_view(), name='api-tracklist-list'),
    path('api/tracklists/<int:tracklistID>', api_views.TracklistListDetailedApiView.as_view(), name='api-tracklist-list-one'),
    path('api/songs/<int:tracklistID>', api_views.TracklistListDetailedApiView.as_view(), name='api-song-list-one'),
    path('', views.album_view, name='index'),
    path('albums/<int:albumID>', views.single_album_view, name='album-list-one'),
    path('albums/new', views.new_album_form_view, name='album-new'),
    path('albums/', views.create_album_view, name='album-create'),
    path('albums/<int:albumID>/delete', views.delete_album_view, name='album-delete-one'),
    path('albums/<int:albumID>/edit', views.edit_album_form_view, name='album-edit-one'),
    path('albums/<int:albumID>/<slug:slug>', views.single_album_view, name='album-list-one'),
     path('signup/', views.signup_view, name='signup'),
]
