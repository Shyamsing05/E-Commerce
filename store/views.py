from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import *
from .models import *
from rest_framework import viewsets
from rest_framework.decorators import action
import uuid




"""
class ProductApiView(APIView):
       def get(self,request):
       Product=Products.objects.all()
       serializer=ProductSerializer(Product)
       return Response(serializer.data)
       

class ProductViewset(viewsets.ModelViewSet):       
      queryset=Product.objects.all()
      serializer_class=productSerializer
           
#api view
class productApiView(APIView):

    def get(self,request):
        return Response({"message":"helloworld"})

    def post(self,request):
        return Response({"message":"helloworld POST"})

    def put(self,request,pk):
         product = Product.objects.get(pk=pk)
         serializer = ProductSerializer(product, data=request.data)
         if serializer.is_valid():
             serializer.save()
             return Response(serializer.data)
         return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

    def patch(self,request,pk):
        product = Product.objects.get(pk=pk)
        serializer = ProductSerializer(product, data=request.data,partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

    def delete(self,request,pk):
        product = Product.objects.get(pk=pk)
        product.delete()
        return Response({"message":"deleted"})

#genericview
class ProductListCreateView(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    GenericAPIView
):

    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def get(self, request):
        return self.list(request)

    def post(self, request):
        return self.create(request)

"""

class ProductViewset(viewsets.ModelViewSet):
      queryset=Products.objects.all()
      serializer_class=ProductSerializer

class ServiceViewset(viewsets.ModelViewSet):
      queryset=Services.objects.all()
      serializer_class = ServiceSerializer

class ServiceActivationViewset(viewsets.ModelViewSet):
      queryset=ServiceActivation.objects.all()
      serializer_class = ServiceActivationSerializer

      @action(detail=True, methods=['patch'])
      def update_request_status(self,request,pk=None):

          activation = self.get_object()
          status = request.data.get("request_status")

          if status not in ["approved","rejected"]:
              return Response(
                  {"error":"Invalid request status"},
                   status=400
              )

          activation.request_status = status
          activation.save()

          return Response({
                "message": f"Service request {status} successfully",
                "request_id": activation.request_id,
                "customer": activation.customer.name,
                "service": activation.service.service_name,
                 "status": activation.request_status
})

      def perform_create(self, serializer):
          customer = serializer.validated_data['customer']
          service = serializer.validated_data['service']

          if not customer.status:
              raise ValidationError("customer is inactive")

          if not service.status:
              raise ValidationError("service is inactive")

          already_exists = ServiceActivation.objects.filter(
              customer=customer,
              service=service,
              request_status="approved"
          ).exists()

          if already_exists :
              raise ValidationError("Service is already activated")

          serializer.save()

class CustomerViewset(viewsets.ModelViewSet):

        queryset = CustomerManagement.objects.all()
        serializer_class = CustomerSerializer

        def get_queryset(self):
            city = self.request.query_params.get('city')
            name = self.request.query_params.get('name')
            status = self.request.query_params.get('status')

            queryset = CustomerManagement.objects.all()

            if city:
                return CustomerManagement.objects.filter(city__icontains=city)
            if name:
                return CustomerManagement.objects.filter(name__icontains=name)
            if status:
                return CustomerManagement.objects.filter(name__icontains=status)

            return queryset

        @action(detail=True, methods=['get'])
        def account_info(self, request, pk=None):
            customer= self.get_object()

            activations = ServiceActivation.objects.filter(
                customer=customer,request_status="approved"
            )
            active_services = [activation.service.service_name
                               for activation in activations]
            data={
                "customer_id": customer.customer_id,
                "name":customer.name,
               "email":customer.email,
               "active_services": active_services,

            }
            return Response(data)

        @action(detail=True, methods=['get'])
        def service_history(self, request, pk=None):
            customer = self.get_object()

            activations = ServiceActivation.objects.filter(
                customer=customer)

            history=[]
            for activation in activations:
                history.append({ "service": activation.service.service_name,
                                 "requested_date": activation.requested_date,
                                 "status": activation.request_status,

                               })


            return Response(history)

        @action(detail=True, methods=['get'])
        def bill_summary(self,request,pk=None):
            customer = self.get_object()

            activations = ServiceActivation.objects.filter(
            customer=customer,
            request_status="approved"
        )

            total_bill = 0
            services = []

            for activation in activations:
                total_bill += activation.service.price

                services.append({
                "service": activation.service.service_name,
                "price": activation.service.price,
                "status": activation.request_status,
            })

            data = {
                "customer": customer.name,
                "services": services,
                "total_bill": total_bill
            }
            return Response(data)

        @action(detail=True, methods=['post'])
        def make_payment(self,request,pk=None):

            customer = self.get_object()
            activations = ServiceActivation.objects.filter(customer=customer,request_status="approved")


            if not activations.exists():
                    return Response(
                        {"message": "No approved services found."},
                        status=404
                    )
            if Payment.objects.filter(
                            customer=customer,
                            payment_status="success"
                    ).exists():
                        return Response(
                            {"message": "Payment already completed."},
                            status=status.HTTP_400_BAD_REQUEST
                        )
            bill = sum(a.service.price for a in activations)
            payment = Payment.objects.create(
                customer=customer,
                amount=bill,
                payment_status="pending",
                transaction_id=f"TXN{uuid.uuid4().hex[:8].upper()}"
            )
            serializer = PaymentSerializer(payment)
            return Response(serializer.data)


class DashboardView(APIView):
        permission_classes = [IsAuthenticated]
        def get(self,request):
            total_customers = CustomerManagement.objects.count()
            active_customers = CustomerManagement.objects.filter(status=True).count()
            total_services = Services.objects.count()
            total_activation_requests = ServiceActivation.objects.count()

            data={ "total_customers": total_customers,
                   "active_customers": active_customers,
                   "total_services": total_services,
                  "total_activation_requests": total_activation_requests,

                 }
            return Response(data)