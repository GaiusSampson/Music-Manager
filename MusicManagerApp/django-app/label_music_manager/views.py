# Use this file for your templated views only
from django.shortcuts import render, redirect, get_object_or_404, HttpResponse, HttpResponseRedirect
from .forms import AlbumForm, SignUpForm
from .models import Album, Song, AlbumTracklistItem, MusicManagerUser
from django.core.exceptions import PermissionDenied
from django.contrib.auth import login

from django.core.exceptions import ValidationError, ObjectDoesNotExist
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.decorators import permission_required

def artist_own_or_editor(request, album):
    if request.user.has_perm('label_music_manager.editor'):
        return True
    elif request.user.has_perm('label_music_manager.artist'):
        if album.artist == get_name(request):
            return True
    return False

def signup_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            MusicManagerUser.objects.create(user=user, display_name=user.username)
            login(request, user)
            return redirect('index')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})

# get a valid name value for the user to display on the screen
def get_name(request):
    try:
        user = MusicManagerUser.objects.get(user=request.user)
        display_name = user.display_name
        if not display_name:
            display_name = request.user.username
    except (ObjectDoesNotExist, TypeError):
            display_name = _("guest")
    return display_name



def validate_album_forms(form, request, type):
    if form.is_valid():
        album = form.save(commit=False)

        #ensure the cover image actually updates to the one selectd
        if 'cover_image' in request.FILES:
            album.cover_image = request.FILES['cover_image']

        album.save()

        #create tracklists for the album and delete existing ones to avoid duplicates if editing
        if type == "edit":
            for tracklist in AlbumTracklistItem.objects.filter(album=album.id):
                tracklist.delete()

        selected_song_ids = form.cleaned_data['tracks'].values_list('id', flat=True)
        selected_songs_count = 0
        for song_id in selected_song_ids:
            song = Song.objects.get(id=song_id)
            if not AlbumTracklistItem.objects.filter(album=album, song=song).exists():
                selected_songs_count += 1

                AlbumTracklistItem.objects.create(
                    album=album,
                    song=song,
                    position=selected_songs_count
                )
            
        #return different pages depending on whether the form was an edit or create    
        if type == "edit":
            messages.add_message(request, messages.INFO, _('Album Updated'))
            return form, redirect(single_album_view, album.id, album.slug)
        elif type == "create":
            messages.add_message(request, messages.INFO, _('Album Created'))
            return form, redirect(album_view)
    #return false if the form is not valid so the errors can be dealt with in the view
    return form, False

def album_view(request):
    context = {}
    context["album_list"] = Album.objects.all()
    context["display_name"] = get_name(request)

    return render(request, "label_music_manager/album_view.html", context)

def single_album_view(request, albumID, slug=None):
    #handle album edit requests
    if (request.method == "POST") or (request.method == "PUT") or (request.method == "PATCH"):
        album = get_object_or_404(Album, id=albumID)
        form = AlbumForm(request.POST or None, instance=album)
        if not artist_own_or_editor(request, album):
            raise PermissionDenied
        
        try: 
            form, valid = validate_album_forms(form, request, "edit")
            if valid != False:
                return valid
            raise Exception("form is not valid")
        
        #rerender the form if there are any errors
        except Exception:
            form.add_error(None, _(f"Couldn't submit form due to: {str(Exception)}"))
            return render(request, "label_music_manager/edit_view.html", {'form': form, 'album': album, 'display_name': get_name(request)})
        
    #allow for direct delete in single album view, but this will be handled by the delete page for the website
    if (request.method == "DELETE"):    
        album = get_object_or_404(Album, id=albumID)
        if request.user.has_perm('label_music_manager.editor'):
            album.delete()
            messages.add_message(request, messages.INFO, _('Album Deleted'))
            return redirect(album_view)
        else:
            raise PermissionDenied
        

    context ={}

    context["album"] = get_object_or_404(Album, id=albumID)
    context["display_name"] = get_name(request)
    return render(request, "label_music_manager/single_album.html", context)


def edit_album_form_view(request, albumID):
    album = get_object_or_404(Album, id=albumID)
    display_name = get_name(request)

    if not artist_own_or_editor(request, album):
        raise PermissionDenied


    context ={}
    form = AlbumForm(request.POST or None, instance=album)
    #artists cannot change thier name on their own albums
    if request.user.has_perm('label_music_manager.artist'):
        form.fields['artist'].widget.attrs.update({'readonly': 'readonly'})


    context['album'] = album
    context["form"] = form
    context["display_name"] = display_name
        
    return render(request, "label_music_manager/edit_view.html", context)
    

@permission_required('label_music_manager.editor', raise_exception=True)
def new_album_form_view(request):
    context ={}

    form = AlbumForm(request.POST or None,)
    
    context["form"] = form
    context["display_name"] = get_name(request)
        
    return render(request, "label_music_manager/create_view.html", context)


@permission_required('label_music_manager.editor', raise_exception=True)
def create_album_view(request):
    #redirect the user so they dont get a 404 if trying to get /albums
    if request.method != "POST":
        return redirect('album-new')

    form = AlbumForm(request.POST or None,)
    
    try:    
        form, valid = validate_album_forms(form, request, "create")
        if valid != False:
            return valid
        raise Exception("form is not valid")
    
    #rerender the form if there are any errors
    except Exception:
        form.add_error(None, f"Couldn't submit form due to: {str(Exception)}")
        return render(request, "label_music_manager/create_view.html", {'form': form, 'display_name': get_name(request)})

#editors and artist can see the delete page but only editors can post
def delete_album_view(request, albumID):
    album = get_object_or_404(Album, id=albumID)
    if not artist_own_or_editor(request, album):
        raise PermissionDenied
    if request.method == 'POST':
        if request.user.has_perm('label_music_manager.editor'):
            album.delete()
            messages.add_message(request, messages.INFO, _('Album Deleted'))
            return redirect(album_view)
        else:
            raise PermissionDenied

        
    context ={}
    context["album"] = get_object_or_404(Album, id=albumID)
    context["display_name"] = get_name(request)
    return render(request,  "label_music_manager/delete_confirm.html", context)
   
