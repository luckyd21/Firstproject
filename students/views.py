from django.http import HttpResponse
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from .forms import RegisterForm

from pyexpat.errors import messages

from .models import Student
from .forms import StudentForm
from django.contrib.auth.models import User
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes
from django.core.mail import EmailMessage
from django.contrib.auth.tokens import default_token_generator
@login_required
def student_list(request):
    query = request.GET.get('q','')
    sort = request.GET.get('sort','')
    students = Student.objects.filter(user=request.user)
    if query:
        students=Student.filter(name__icontains=query)
    if sort:
        students=Student.objects.order_by(sort)

    paginator= Paginator(students,5)
    page_number = request.GET.get('page')
    students = paginator.get_page(page_number)
    return render(request, 'students/list.html',{'students':students,'query':query,'sort':sort})
@login_required
def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save(commit=False)
            student.user =request.user
            student.save()
            return  redirect('student_list')
    else:
        form = StudentForm()
    return render(request, 'students/create.html',{'form':form})
@login_required
def student_update(request, id):
    student = get_object_or_404(Student, id= id, user = request.user)
    if request.method == 'POST':
        form = StudentForm(request.POST,instance=student)
        if form.is_valid():
            form.save()
            return redirect('student_list')
    else:
        form = StudentForm(instance=student)
    return render(request,'students/create.html',{'form':form})
@login_required
def student_delete(request,id):
    student = get_object_or_404(Student, id=id, user = request.user)
    if request.method == 'POST':
        student.delete()
        return redirect('student_list')
    return render(request,'students/delete.html',{'student':student})
def register(request):
    if request.method=='POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active= False
            user.save()
            current_site = get_current_site(request)
            mail_subject = 'Activate your account'
            messages=render_to_string('students/activation_email.html',{'user':user, 'domail':current_site.domain,
                            'uid':urlsafe_base64_encode(force_bytes(user.pk)),'token':default_token_generator.make_token(user)})
            email= EmailMessage(mail_subject,messages, to=[user.email])
            email.send()
            return render(request,'students/email_sent.html')
    else:
        form = RegisterForm()
    return  render(request,'students/register.html',{'form':form})



@login_required
def profile(request):
    return render(request, 'students/profile.html')
@login_required
def activate(request,uidb64,token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user= User.objects.get(pk=uid)
    except:
        user = None
    if user is not None and default_token_generator.check_token(user, token):
        user.is_active= True
        user.save()
        return redirect('login')
    else:
        return HttpResponse('Activation link is invalid!')



# Create your views here.
