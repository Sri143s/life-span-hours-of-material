
from django.urls import path
from . import views
   


urlpatterns = [
    path('', views.index, name='index'),
    path('result/', views.result, name='result'),
    path('contact/', views.contact, name='contact'),
    path('product/', views.product, name='product'),
    path('signup/', views.signup, name='signup'),
    path('signin/', views.signin, name='signin'),
    path('logout/', views.logout, name='logout'),
    path('prediction/', views.prediction, name='prediction'),
    path('predict_lo/', views.predict_lo, name='predict_lo'),
    path('code/', views.code, name='code')

]
