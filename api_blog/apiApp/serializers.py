from rest_framework import serializers
from .models import Blog
from accounts.models import User

class BlogSerializer(serializers.ModelSerializer):
    # author = UserSerializer()

    def to_representation(self, instance):
        info =super().to_representation(instance)
        user_id = info.get('author')
        if user_id:
            author = User.objects.get(id=user_id)
            info['author'] = {
                'fullname': f'{author.first_name} {author.last_name}',
                'email': author.email,
                'passport': author.passport.url if author.passport else None,

        }
        
        return info


    class Meta:
        model = Blog
        fields = "__all__"

    def create(self, validated_data):
        request = self.context['request']
        
        validated_data['author'] = request.user

        return super().create(validated_data)