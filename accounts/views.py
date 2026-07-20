from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import RegisterSerializer,LoginSeriallizer
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
import requests
from dotenv import load_dotenv
import os
load_dotenv()

GROQ_API_KEY=os.getenv("GROQ_API_KEY")
class RegisterView(APIView):
  def post(self,request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
      serializer.save()
      return Response(
        {
          "message":"registered sucessfully"
        },
        status = status.HTTP_201_CREATED
      )
    return Response(
      serializer.errors,
      status = status.HTTP_400_BAD_REQUEST
    )

class LoginView(APIView):
  def post(self,request):
    serializer = LoginSeriallizer(data = request.data)
    if serializer.is_valid():
      user = serializer.validated_data['user']
      refresh = RefreshToken.for_user(user)
      return Response(
        {
          "message":"login sucessful",
          "access":str(refresh.access_token),
          "refresh":str(refresh)
        },
        status = status.HTTP_200_OK
      )
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
  
class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self,request):
      return Response({
        "username":request.user.username,
        "email":request.user.email
      })
    
    def patch(self,request):
      user = request.user
      username = request.data.get("username")
      email = request.data.get("email")
      if username:
        user.username = username 
      if email:
        user.email = email 
      user.save()
      return Response({
        "message":"Profile updated successfully",
        "username": user.username,
        "email" : user.email
      },
      status = status.HTTP_200_OK
      )
    
class RecipeView(APIView):
  permission_classes = [IsAuthenticated]
  def post(self,request):
    user_prompt = request.data.get("prompt")
    headers = {
      "Authorization":f"Bearer {GROQ_API_KEY}",
      "Content-Type":"application/json"
    }
    data ={
      "model" : "llama-3.3-70b-versatile",
      "messages":[
       { "role":"system","content":"You are a recipe genie who gives recipes based on ingredients(don't use extra more only use common and providedd ones), step-by-step instructions, and adds jokes."},
       {"role":"user","content": user_prompt}
      ]
    }
    res = requests.post("https://api.groq.com/openai/v1/chat/completions",headers=headers,json=data)
    return Response(res.json(),status=status.HTTP_200_OK)