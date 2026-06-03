from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from .models import User, Resource, Action, Permission, Role, UserRole
from .serializers import (
    RegisterSerializer, LoginSerializer, UserSerializer,
    ResourceSerializer, ActionSerializer, PermissionSerializer,
    RoleSerializer, AssignRoleSerializer
)
from .permissions import ResourcePermission, IsAdmin


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key, 'user_id': user.id})


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        request.user.auth_token.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class DeleteAccountView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        user.is_active = False
        user.save()
        Token.objects.filter(user=user).delete()
        return Response({'detail': 'Аккаунт деактивирован'}, status=status.HTTP_204_NO_CONTENT)


# Mock-ресурсы

class ProductListView(APIView):
    permission_classes = [permissions.IsAuthenticated, ResourcePermission]
    resource = 'products'
    action = 'view'

    def get(self, request):
        return Response([{'id': 1, 'name': 'Товар А'}, {'id': 2, 'name': 'Товар Б'}])


class ProductCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated, ResourcePermission]
    resource = 'products'
    action = 'create'

    def post(self, request):
        return Response({'detail': 'Товар создан (имитация)'}, status=status.HTTP_201_CREATED)


class OrderListView(APIView):
    permission_classes = [permissions.IsAuthenticated, ResourcePermission]
    resource = 'orders'
    action = 'view'

    def get(self, request):
        return Response([{'id': 101, 'total': 5000}, {'id': 102, 'total': 3200}])


# Административные эндпоинты

class ResourceListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    queryset = Resource.objects.all()
    serializer_class = ResourceSerializer


class ResourceDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    queryset = Resource.objects.all()
    serializer_class = ResourceSerializer


class ActionListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    queryset = Action.objects.all()
    serializer_class = ActionSerializer


class ActionDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    queryset = Action.objects.all()
    serializer_class = ActionSerializer


class PermissionListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer


class PermissionDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer


class RoleListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    queryset = Role.objects.all()
    serializer_class = RoleSerializer


class RoleDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    queryset = Role.objects.all()
    serializer_class = RoleSerializer


class UserAssignRoleView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def post(self, request, pk):
        serializer = AssignRoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        role_id = serializer.validated_data['role_id']
        try:
            user = User.objects.get(pk=pk)
            role = Role.objects.get(pk=role_id)
        except (User.DoesNotExist, Role.DoesNotExist):
            return Response(
                {'error': 'Пользователь или роль не найдены'},
                status=status.HTTP_404_NOT_FOUND
            )
        UserRole.objects.get_or_create(user=user, role=role)
        return Response(
            {'detail': f'Роль {role.name} назначена пользователю {user.email}'}
        )


class UserRevokeRoleView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def delete(self, request, pk):
        serializer = AssignRoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        role_id = serializer.validated_data['role_id']
        try:
            user_role = UserRole.objects.get(user_id=pk, role_id=role_id)
            user_role.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except UserRole.DoesNotExist:
            return Response(
                {'error': 'Связь не найдена'},
                status=status.HTTP_404_NOT_FOUND
            )