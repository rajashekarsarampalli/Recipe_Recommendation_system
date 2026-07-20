from .models import User 
from rest_framework import serializers 
from django.contrib.auth import authenticate

class RegisterSerializer(serializers.ModelSerializer):
  class Meta:
    model = User 
    fields = ['username','password','email']
    extra_kwargs ={
      "password":{
        "write_only":True
      }
    }

  def create(self,validated_data):
    password = validated_data.pop("password")
    user = User(**validated_data)
    user.set_password(password)
    user.save()
    return user

class LoginSeriallizer(serializers.Serializer):
  username = serializers.CharField(required=True)
  password = serializers.CharField(required=True,write_only=True)

  def validate(self,attrs):
    user = authenticate(username=attrs["username"],password=attrs["password"])
    if not user:
      raise serializers.ValidationError(
        "invalid username and password"
      )
    attrs["user"] = user 
    return attrs
  


  