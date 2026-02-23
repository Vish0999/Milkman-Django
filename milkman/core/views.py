from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum
from .models import UserProfile, Customer, MilkCategory, Delivery, Subscription
from .serializers import (
    UserSerializer, CustomerSerializer, MilkCategorySerializer, 
    DeliverySerializer, SubscriptionSerializer
)
from django.contrib.auth.models import User

# 1. User Management API
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Users can only manage their own profile unless admin
        user = self.request.user
        if user.is_staff:
            return User.objects.all()
        return User.objects.filter(id=user.id)

# 2. Customer Management API
class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'id']

# 3. Milk Quantity Tracking API
class DeliveryViewSet(viewsets.ModelViewSet):
    queryset = Delivery.objects.all()
    serializer_class = DeliverySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['customer', 'delivery_date', 'category']
    ordering_fields = ['delivery_date', 'quantity']

    @action(detail=False, methods=['get'])
    def daily_update(self, request):
        """Endpoint for daily updates (just a list for now, but could be bulk create)"""
        date = request.query_params.get('date')
        if date:
            deliveries = self.queryset.filter(delivery_date=date)
            serializer = self.get_serializer(deliveries, many=True)
            return Response(serializer.data)
        return Response({"error": "Date parameter required"}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def monthly_report(self, request):
        """Monthly consumption report"""
        month = request.query_params.get('month') # Format: YYYY-MM
        customer_id = request.query_params.get('customer')
        
        if not month:
             return Response({"error": "Month parameter (YYYY-MM) required"}, status=status.HTTP_400_BAD_REQUEST)
        
        year, month_num = month.split('-')
        deliveries = self.queryset.filter(delivery_date__year=year, delivery_date__month=month_num)
        
        if customer_id:
            deliveries = deliveries.filter(customer_id=customer_id)
            
        total_quantity = deliveries.aggregate(Sum('quantity'))['quantity__sum'] or 0
        total_price = deliveries.aggregate(Sum('price'))['price__sum'] or 0
        
        return Response({
            "month": month,
            "customer_id": customer_id,
            "total_quantity": total_quantity,
            "total_price": total_price,
            "deliveries": self.get_serializer(deliveries, many=True).data
        })

    @action(detail=False, methods=['get'])
    def history(self, request):
        """Quantity history tracking"""
        customer_id = request.query_params.get('customer')
        if not customer_id:
             return Response({"error": "Customer ID required"}, status=status.HTTP_400_BAD_REQUEST)
        
        deliveries = self.queryset.filter(customer_id=customer_id).order_by('-delivery_date')
        page = self.paginate_queryset(deliveries)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(deliveries, many=True)
        return Response(serializer.data)

# 4. Milk Category Management API
class MilkCategoryViewSet(viewsets.ModelViewSet):
    queryset = MilkCategory.objects.all()
    serializer_class = MilkCategorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['is_available']
    ordering_fields = ['price_per_liter']

# 5. Subscription Management API
class SubscriptionViewSet(viewsets.ModelViewSet):
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['customer', 'status']

    @action(detail=True, methods=['post'])
    def pause(self, request, pk=None):
        subscription = self.get_object()
        subscription.status = 'paused'
        subscription.save()
        return Response({'status': 'subscription paused'})

    @action(detail=True, methods=['post'])
    def resume(self, request, pk=None):
        subscription = self.get_object()
        subscription.status = 'active'
        subscription.save()
        return Response({'status': 'subscription resumed'})

    @action(detail=False, methods=['get'])
    def history(self, request):
        """Subscription history"""
        customer_id = request.query_params.get('customer')
        if not customer_id:
             return Response({"error": "Customer ID required"}, status=status.HTTP_400_BAD_REQUEST)
        
        subscriptions = self.queryset.filter(customer_id=customer_id)
        serializer = self.get_serializer(subscriptions, many=True)
        return Response(serializer.data)
