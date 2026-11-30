from django.urls import path
from accounts.views import activate_email, login_page, logout_page, register_page

urlpatterns = [
   path('login/' , login_page , name="login" ),
   path('register/' , register_page , name="register"),
   path('logout/' , logout_page , name="logout"),
   path('activate/<email_token>/' , activate_email , name="activate_email"),
]
