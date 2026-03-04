from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Blog
from .serializers import BlogSerializer
from rest_framework.views import APIView
from rest_framework import generics
from rest_framework import mixins, viewsets
from django.db.models import Q
from django.core.cache import cache
from rest_framework_extensions.cache.decorators import cache_response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.decorators import permission_classes

# Create your views here.

# Function-based views
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticatedOrReadOnly])
def blog_list(request):
    if request.method == 'GET':
        blogs = Blog.objects.all()
        serializer = BlogSerializer(blogs, many = True)
        return Response(serializer.data, status=status.HTTP_200_OK)
        


    elif request.method == 'POST':
        serializer = BlogSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticatedOrReadOnly])
def blog_detail(request, id):
    try:
        blog = Blog.objects.get(id=id)
    except Blog.DoesNotExist:
        return Response({'error': 'Blog not found'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = BlogSerializer(blog)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'PUT':
        serializer = BlogSerializer(blog, data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        blog.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
# APIView class-based view
class BlogAPIView(APIView):
    blogs = Blog.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly]

    
    def get(self, request, id=None):
        if id:
            blog = self.blogs.filter(id = id).first()
            if not blog:
                return Response({'error': 'Blog not found'}, status=status.HTTP_404_NOT_FOUND)
            serializer = BlogSerializer(blog)

        else:
            serializer = BlogSerializer(self.blogs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = BlogSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, id=None):
        blog = self.blogs.filter(id = id).first()
        if not blog:
            return Response({'error': 'Blog not found'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = BlogSerializer(blog, data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        


    def delete(self, request, id=None):
        blog = self.blogs.filter(id = id).first()
        if not blog:
            return Response({'error': 'Blog not found'}, status=status.HTTP_404_NOT_FOUND)
        blog.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

# Generic class-based views
class BlogView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Blog.objects.all()
    serializer_class = BlogSerializer
    permission_classes = []  

    # def get_queryset(self):
    #     return super().get_queryset()


#Mixins
class BlogMixinView(mixins.CreateModelMixin,
                    mixins.ListModelMixin,
                    mixins.RetrieveModelMixin,
                    mixins.UpdateModelMixin,
                    mixins.DestroyModelMixin,
                    generics.GenericAPIView,
                    ):
    queryset = Blog.objects.all()
    serializer_class = BlogSerializer
    permission_classes = [] 

    @cache_response()
    def get(self, request, pk=None):
        if pk:
            return self.retrieve(request)
        else:
            return self.list(request)
    
    def post(self, request):
        return self.create(request)
    
    def put(self, request, pk=None):
        return self.update(request, pk)
    
    def delete(self, request, pk=None):
        return self.destroy(request, pk)
    

# ViewSets
class BlogViewSet(viewsets.ModelViewSet):
    queryset = Blog.objects.all()
    serializer_class = BlogSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    # pagination_class = CustomPagination


    def get_queryset(self):
        search = self.request.query_params.get('search')
        status = self.request.query_params.get('status')
        queryset = self.queryset

        data = cache.get("blog_queryset")
        if data:
            queryset = data
        else:
            queryset = self.queryset
            cache.set("blog_queryset", queryset, 60*15)  # Cache for 15 minutes


        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(content__icontains=search) |
                Q(author__username__icontains=search) 
            )
        if status:
            if status.lower() == 'approved':
                queryset = queryset.filter(approved=True)
            else:
                queryset = queryset.filter(approved=False)
        
        return queryset