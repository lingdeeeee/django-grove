from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import FieldNote, Adoption


class RegisterForm(UserCreationForm):
    """注册表单：用户名 + 邮箱 + 两次密码。"""

    email = forms.EmailField(label='邮箱', required=False, widget=forms.EmailInput(attrs={
        'class': 'input', 'placeholder': 'you@example.com', 'autocomplete': 'email',
    }))

    class Meta:
        model = User
        fields = ('username', 'email')
        labels = {'username': '用户名'}
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'input', 'placeholder': '2-20 个字符，字母 / 数字 / @/./+/-/_', 'autocomplete': 'username',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].label = '密码'
        self.fields['password2'].label = '确认密码'
        self.fields['password1'].widget.attrs.update({'class': 'input', 'placeholder': '至少 8 位，不要纯数字'})
        self.fields['password2'].widget.attrs.update({'class': 'input', 'placeholder': '再次输入密码'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data.get('email', '')
        if commit:
            user.save()
        return user


class FieldNoteForm(forms.ModelForm):
    class Meta:
        model = FieldNote
        fields = ('plant', 'title', 'content')
        labels = {'plant': '所属植物', 'title': '手记标题', 'content': '手记正文'}
        widgets = {
            'plant': forms.Select(attrs={'class': 'input'}),
            'title': forms.TextInput(attrs={'class': 'input', 'placeholder': '例如：雨后初晴的樱花'}), 
            'content': forms.Textarea(attrs={'class': 'input textarea', 'rows': 6, 'placeholder': '记录下你看到的叶、花、气味与光线……'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Plant
        self.fields['plant'].queryset = Plant.objects.select_related('category').all()


class AdoptionForm(forms.ModelForm):
    """认养表单：植物由 URL 指定，这里只填写寄语。"""

    class Meta:
        model = Adoption
        fields = ('note',)
        labels = {'note': '守护寄语'}
        widgets = {
            'note': forms.TextInput(attrs={'class': 'input', 'placeholder': '想对这株植物说的话', 'maxlength': 200}),
        }


class AdoptionEditForm(forms.ModelForm):
    class Meta:
        model = Adoption
        fields = ('note', 'status')
        labels = {'note': '守护寄语', 'status': '状态'}
        widgets = {
            'note': forms.TextInput(attrs={'class': 'input', 'maxlength': 200}),
            'status': forms.Select(attrs={'class': 'input'}),
        }


class GroveLoginForm(AuthenticationForm):
    """带样式的登录表单，配合 Django 自带认证使用。"""

    error_messages = {
        'invalid_login': '用户名或密码不正确，请再试一次。',
        'inactive': '该账号已被停用。',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = '用户名'
        self.fields['password'].label = '密码'
        self.fields['username'].widget.attrs.update({
            'class': 'input', 'placeholder': '请输入用户名', 'autocomplete': 'username', 'autofocus': True,
        })
        self.fields['password'].widget.attrs.update({
            'class': 'input', 'placeholder': '请输入密码', 'autocomplete': 'current-password',
        })
