from rest_framework import views, viewsets, status
from rest_framework.generics import GenericAPIView
import joblib
import os
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .models import UserProfile
from .serializers import RegisterSerializer, LoginSerializer, DiabetesSerializer, UserProfileSerializer
from django.conf import settings

class RegisterView(GenericAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)

        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token)
        })

class LoginView(GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)

        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token)
        })

class LogoutView(GenericAPIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            refresh_token = request.data['refresh']
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception:
            return Response({'detail': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'detail': 'Successfully logged out'}, status=status.HTTP_200_OK)

class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserProfile.objects.filter(id=self.request.user.id)

model_path = os.path.join(settings.BASE_DIR, 'model (3).pkl')
model = joblib.load(model_path)

scaler_path = os.path.join(settings.BASE_DIR, 'scaler (3).pkl')
scaler = joblib.load(scaler_path)

class DiabetesAPIView(views.APIView):

    def post(self, request):
        serializer = DiabetesSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data

            features = list(data.values())

            scaled_data = scaler.transform([features])
            predict = model.predict(scaled_data)[0]
            prob = model.predict_proba(scaled_data)[0][1]

            diabetes_data = serializer.save(
                predict=bool(predict),
                probability=float(prob)
            )

            return Response(
                {'data': DiabetesSerializer(diabetes_data).data},
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)