from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.contrib import messages


def student_login(request):

    if request.user.is_authenticated:
        if request.user.role == 'ADMIN':
            return redirect('admin_dashboard')
        elif request.user.role == 'TEACHER':
            return redirect('teacher_dashboard')
        return redirect('student_dashboard')

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            if user.role in ['ADMIN', 'TEACHER', 'STUDENT']:

                login(request, user)

                if user.role == 'ADMIN':
                    return redirect('admin_dashboard')

                elif user.role == 'TEACHER':
                    return redirect('teacher_dashboard')

                return redirect('student_dashboard')

        messages.error(
            request,
            'Invalid username or password.'
        )

    return render(request, 'accounts/student_login.html')


def user_logout(request):

    logout(request)

    return redirect('student_login')