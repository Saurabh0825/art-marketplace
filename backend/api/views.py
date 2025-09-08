
from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate, get_user_model
from django.db import transaction
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser
from .models import Artwork, CartItem, Order, OrderItem, OrderStatus, OrderStatusHistory
from .serializers import (
    RegisterSerializer, ArtworkSerializer, CartItemSerializer, UserSerializer,
    OrderSerializer, CreateOrderSerializer, OrderStatusSerializer, OrderStatusHistorySerializer
)
User = get_user_model()

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if not user:
            return Response({'detail':'Invalid credentials'}, status=status.HTTP_400_BAD_REQUEST)
        refresh = RefreshToken.for_user(user)
        return Response({'access': str(refresh.access_token), 'refresh': str(refresh), 'user': UserSerializer(user).data})

class ArtworkListCreate(generics.ListCreateAPIView):
    queryset = Artwork.objects.all().order_by('-id')
    serializer_class = ArtworkSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class ArtworkRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = Artwork.objects.all()
    serializer_class = ArtworkSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class ArtworkUploadView(APIView):
    permission_classes = [IsAdminUser]
    def post(self, request):
        title = request.data.get('title')
        description = request.data.get('description','')
        price = request.data.get('price','0')
        image = request.FILES.get('image')
        if not title or not image:
            return Response({'detail':'Title and image are required'}, status=status.HTTP_400_BAD_REQUEST)
        art = Artwork.objects.create(title=title, description=description, price=price, image=image)
        return Response(ArtworkSerializer(art).data, status=status.HTTP_201_CREATED)

class CartListCreate(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        items = CartItem.objects.filter(user=request.user)
        return Response(CartItemSerializer(items, many=True).data)
    def post(self, request):
        ser = CartItemSerializer(data=request.data)
        if ser.is_valid():
            item, created = CartItem.objects.get_or_create(
                user=request.user,
                artwork=ser.validated_data['artwork'],
                defaults={'quantity': ser.validated_data.get('quantity',1)}
            )
            if not created:
                item.quantity += ser.validated_data.get('quantity',1)
                item.save()
            return Response(CartItemSerializer(item).data, status=status.HTTP_201_CREATED)
        return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)

class CartItemDetail(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def delete(self, request, pk):
        try:
            item = CartItem.objects.get(pk=pk, user=request.user)
            item.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except CartItem.DoesNotExist:
            return Response({'detail':'Not found'}, status=status.HTTP_404_NOT_FOUND)

class CreateOrderView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        ser = CreateOrderSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)
        items = ser.validated_data['items']
        with transaction.atomic():
            total = 0
            order = Order.objects.create(user=request.user, total=0)
            for it in items:
                art = Artwork.objects.filter(pk=it['artwork_id']).first()
                if not art:
                    return Response({'detail':f'Artwork {it["artwork_id"]} not found'}, status=status.HTTP_400_BAD_REQUEST)
                qty = it['quantity']
                OrderItem.objects.create(order=order, artwork=art, quantity=qty, price=art.price)
                total += float(art.price) * qty
            # set initial status to Pending if exists
            pending = OrderStatus.objects.filter(name__iexact='Pending').first()
            order.total = total
            if pending:
                order.status = pending
                order.save()
                OrderStatusHistory.objects.create(order=order, status=pending, changed_by=request.user)
            else:
                order.save()
            CartItem.objects.filter(user=request.user).delete()
            return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

class UserOrdersList(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).order_by('-id')

# Admin endpoints
class AdminArtworkViewSet(viewsets.ModelViewSet):
    queryset = Artwork.objects.all().order_by('-id')
    serializer_class = ArtworkSerializer
    permission_classes = [IsAdminUser]

class AdminOrderViewSet(viewsets.ViewSet):
    permission_classes = [IsAdminUser]

    def list(self, request):
        qs = Order.objects.all().order_by('-id')
        ser = OrderSerializer(qs, many=True)
        # include user short info
        data = ser.data
        # attach user info
        for o, obj in zip(data, qs):
            o['user'] = {'id': obj.user.id, 'username': obj.user.username}
        return Response(data)

    def retrieve(self, request, pk=None):
        o = Order.objects.filter(pk=pk).first()
        if not o: return Response({'detail':'Not found'}, status=status.HTTP_404_NOT_FOUND)
        s = OrderSerializer(o).data
        s['user'] = {'id': o.user.id, 'username': o.user.username}
        return Response(s)

    @action(detail=True, methods=['patch'])
    def status(self, request, pk=None):
        o = Order.objects.filter(pk=pk).first()
        if not o: return Response({'detail':'Not found'}, status=status.HTTP_404_NOT_FOUND)
        status_id = request.data.get('status_id')
        st = OrderStatus.objects.filter(pk=status_id).first()
        if not st: return Response({'detail':'Status not found'}, status=status.HTTP_400_BAD_REQUEST)
        o.status = st
        o.save()
        OrderStatusHistory.objects.create(order=o, status=st, changed_by=request.user)
        s = OrderSerializer(o).data
        s['user'] = {'id': o.user.id, 'username': o.user.username}
        return Response(s)

class OrderStatusViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = OrderStatus.objects.all().order_by('id')
    serializer_class = OrderStatusSerializer
    permission_classes = [IsAdminUser]

class OrderHistoryView(generics.ListAPIView):
    serializer_class = OrderStatusHistorySerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        order_id = self.kwargs.get('order_id')
        qs = OrderStatusHistory.objects.filter(order__id=order_id).order_by('changed_at')
        if not self.request.user.is_staff:
            qs = qs.filter(order__user=self.request.user)
        return qs
