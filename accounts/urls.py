
from django.urls import path, reverse_lazy
from django.contrib.auth.views import LoginView, LogoutView

from . import views


class CustomLoginView(LoginView):

    template_name = 'accounts/login.html'

    def get_success_url(self):
        return self.get_redirect_url() or str(reverse_lazy('home'))


urlpatterns = [

    path(
        'login/',
        CustomLoginView.as_view(),
        name='login'
    ),

    path(
        'register/',
        views.register,
        name='register'
    ),

    path(
        'profile/',
        views.profile,
        name='profile'
    ),

    path(
        'profile/edit/',
        views.edit_profile,
        name='edit_profile'
    ),

    path(
        'profile/change-password/',
        views.change_password,
        name='change_password'
    ),

    path(
        'logout/',
        LogoutView.as_view(next_page='home'),
        name='logout'
    ),

]
