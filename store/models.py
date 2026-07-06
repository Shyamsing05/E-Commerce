from django.db import models
from django.forms import IntegerField
from rest_framework import serializers, status


class Products(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField()
    def __str__(self):
        return self.name

class CustomerManagement(models.Model):

       status = [
        ("NEW", "new"),
        ("existing", "Existing"),
        ]
       customer_id = models.AutoField(primary_key=True)
       name = models.CharField(max_length=100)
       email = models.EmailField(max_length=200)
       address = models.CharField(max_length=100)
       city = models.CharField(max_length=100)
       date_of_birth = models.DateField()
       status = models.CharField(max_length=10, choices=status, default="NEW")
       created_at = models.DateTimeField(auto_now_add=True)

       def __str__(self):
           return self.name


class Services(models.Model):
      services  = [("broadband","BROADBAND"),
                   ("prepaid","PREPAID"),
                   ("postpaid","POSTPAID"),
                   ("none","NONE"),
                   ]
      status = [
          ("new", "NEW"),
          ("existing", "EXISTING"),
          ('select',"SELECT"),
      ]
      service_id = models.AutoField(primary_key=True)
      service_name = models.CharField(max_length=10,choices=services, default="none")
      description = models.TextField()
      price = models.DecimalField(max_digits=10, decimal_places=2)
      status = models.CharField(max_length=10, choices=status, default="select")

      def __str__(self):
          return self.service_name

class ServiceActivation(models.Model):
      status = [
          ("pending","PENDING"),
          ("approved","APPROVED"),
          ("rejected","REJECTED"),

      ]
      servicess = [("broadband", "BROADBAND"),
                  ("prepaid", "PREPAID"),
                  ("postpaid", "POSTPAID"),
                   ("fiber","FIBER"),
                   ("dth","DTH"),
                  ("NONE", "none"),
                  ]
      request_id = models.AutoField(primary_key=True)
      customer = models.ForeignKey(CustomerManagement, on_delete=models.CASCADE)
      service = models.ForeignKey(Services, on_delete=models.CASCADE,choices=servicess, default="none")
      request_status = models.CharField(max_length=10, choices=status, default="pending")
      requested_date = models.DateTimeField(auto_now_add=True)
      activated_date = models.DateTimeField(auto_now=True)

      def __str__(self):
          return self.service.name


class Payment(models.Model):

      status = [
          ("pending","PENDING"),
          ("success","SUCCESS"),
          ("failed","FAILED"),
         ]
      customer = models.ForeignKey(CustomerManagement, on_delete=models.CASCADE,related_name="payments")
      amount = models.DecimalField(max_digits=10, decimal_places=2)
      payment_date = models.DateTimeField(auto_now_add=True)
      payment_status = models.CharField(max_length=10, choices=status, default="pending")
      transaction_id = models.CharField(max_length=100,unique=True)

      def __str__(self):
          return f"{self.customer.customer_name} - {self.amount}"