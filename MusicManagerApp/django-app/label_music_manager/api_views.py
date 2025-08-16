# Use this file for your API viewsets only
from rest_framework import status
from .models import Album, Song, AlbumTracklistItem
from .serializers import AlbumSerializer, SongSerializer, AlbumTracklistItemSerializer
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.reverse import reverse
from rest_framework.renderers import HTMLFormRenderer, JSONRenderer, BrowsableAPIRenderer
from django.utils.translation import gettext_lazy as _

class BaseAPIView(APIView):
    model = None
    serializer_class = None
    #potential headers for json file with many objects
    header1 = None
    header2 = None
    renderer_classes = (BrowsableAPIRenderer, JSONRenderer, HTMLFormRenderer)

    def get(self, request, *args, **kwargs):
        objects = self.model.objects.all()
        serializer = self.serializer_class(objects, many=True, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def post(self, request, *args, **kwargs):
    
        try:
            # Check if in the json file there is an Albums header and take post request as many
            objects_data = request.data.get(self.header1, None) or request.data.get(self.header2, None)
            
            if objects_data: 
                if not isinstance(objects_data, list):  
                    return Response({"error": _(f"Invalid data format. {self.header1} must be a list.")}, status=status.HTTP_400_BAD_REQUEST)
                
                serializer = self.serializer_class(data=objects_data, many=True)
                if serializer.is_valid():
                    serializer.save()
                    return Response(serializer.data, status=status.HTTP_201_CREATED)
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
            else:  # if no header take one object
                serializer = self.serializer_class(data=request.data)
                if serializer.is_valid():
                    serializer.save()
                    return Response(serializer.data, status=status.HTTP_201_CREATED)
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({"error": _(str(e))}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class BaseAPIDetailedView(APIView):
    model = None
    serializer_class = None
    id_string = None

    def get_id(self, id_string):
        id = self.kwargs.get(id_string)
        return id

    def get_object(self, id_string):
        try:
            return self.model.objects.get(id=self.get_id(id_string))
        except self.model.DoesNotExist:
            return None

    def get(self, request, *args, **kwargs):
            object_instance = self.get_object(self.id_string)
            if not object_instance:
                return Response({"error": _("No object with this ID")}, status=status.HTTP_404_NOT_FOUND)
            serializer = self.serializer_class(object_instance, context={'request': request})
            return Response(serializer.data, status=status.HTTP_200_OK)
            

    def delete(self, request, *args, **kwargs):
           object_instance = self.get_object(self.id_string)
           if not object_instance:
               return Response({"error": _("No object with this ID")}, status=status.HTTP_404_NOT_FOUND)
           object_instance.delete()
           return Response({"res": _("object deleted")}, status=status.HTTP_200_OK)
    
    def put(self, request, *args, **kwargs):
        object_instance= self.get_object(self.id_string)
        if not object_instance:
            return Response({"error": _("No object with this ID")}, status=status.HTTP_404_NOT_FOUND)

        serializer = self.serializer_class(instance=object_instance, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def patch(self, request, *args, **kwargs):
        object_instance= self.get_object(self.id_string)
        if not object_instance:
            return Response({"error": _("No object with this ID")}, status=status.HTTP_404_NOT_FOUND)

        serializer = self.serializer_class(instance=object_instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class AlbumListApiView(BaseAPIView):
    model = Album
    serializer_class = AlbumSerializer
    header1 = "Albums"
    header2 = "albums"

class AlbumListDetailedApiView(BaseAPIDetailedView):
    model = Album
    serializer_class = AlbumSerializer
    id_string = "albumID"
    
class SongListApiView(BaseAPIView):
    model = Song
    serializer_class = SongSerializer
    header1 = "Songs"
    header2 = "songs"

class SongListDetailedApiView(BaseAPIDetailedView):
    model = Song
    serializer_class = SongSerializer
    id_string = "songID"

class TracklistListApiView(BaseAPIView):
    model = AlbumTracklistItem
    serializer_class = AlbumTracklistItemSerializer
    header1 = "Tracklists"
    header2 = "tracklists"

class TracklistListDetailedApiView(BaseAPIDetailedView):
    model = AlbumTracklistItem
    serializer_class = AlbumTracklistItemSerializer
    id_string = "tracklistID"

class APIRootView(APIView):

    def get(self, request, format=None):
        return Response({
            'albums': reverse('api-album-list', request=request, format=format),
            'songs': reverse('api-song-list', request=request, format=format),
            'tracklists': reverse('api-tracklist-list', request=request, format=format)
        })