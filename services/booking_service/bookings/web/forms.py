from datetime import date

from django import forms
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError

from bookings.models import Appointment


class EmailAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(
            attrs={
                "placeholder": "seuemail@exemplo.com",
                "autocomplete": "email",
                "autofocus": True,
            }
        ),
    )
    password = forms.CharField(
        label="Senha",
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Sua senha",
                "autocomplete": "current-password",
            }
        ),
    )

    error_messages = {
        "invalid_login": "Email ou senha inválidos.",
        "inactive": "Esta conta está inativa.",
    }

    def clean(self):
        email = self.cleaned_data.get("username")
        password = self.cleaned_data.get("password")

        if email is not None and password:
            UserModel = get_user_model()
            user = UserModel._default_manager.filter(email__iexact=email).first()
            if user is None:
                raise self.get_invalid_login_error()

            self.user_cache = authenticate(
                self.request,
                username=user.get_username(),
                password=password,
            )

            if self.user_cache is None:
                raise self.get_invalid_login_error()

            self.confirm_login_allowed(self.user_cache)

        return self.cleaned_data


class UserRegistrationForm(forms.Form):
    username = forms.CharField(
        label="Nome de usuário",
        max_length=150,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Ex.: Matheus Alves",
                "autocomplete": "username",
            }
        ),
    )
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(
            attrs={
                "placeholder": "seuemail@exemplo.com",
                "autocomplete": "email",
            }
        ),
    )
    password1 = forms.CharField(
        label="Senha",
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Crie uma senha segura",
                "autocomplete": "new-password",
            }
        ),
    )
    password2 = forms.CharField(
        label="Confirmar senha",
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Digite a senha novamente",
                "autocomplete": "new-password",
            }
        ),
    )

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        UserModel = get_user_model()

        if UserModel.objects.filter(username__iexact=username).exists():
            raise ValidationError("Este nome de usuário já está em uso.")

        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        UserModel = get_user_model()

        if UserModel.objects.filter(email__iexact=email).exists():
            raise ValidationError("Este email já possui uma conta cadastrada.")

        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password1")
        password_confirmation = cleaned_data.get("password2")

        if password and password_confirmation and password != password_confirmation:
            raise ValidationError("As senhas não conferem.")

        return cleaned_data

    def save(self):
        UserModel = get_user_model()
        return UserModel.objects.create_user(
            username=self.cleaned_data["username"],
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password1"],
        )


class ScheduleForm(forms.Form):
    barber_id = forms.IntegerField(widget=forms.HiddenInput)
    appointment_date = forms.DateField(
        label="Data",
        widget=forms.DateInput(attrs={"type": "date", "min": date.today().isoformat()}),
    )
    appointment_time = forms.TimeField(label="Horário", widget=forms.HiddenInput)
    payment_method = forms.ChoiceField(label="Pagamento", choices=Appointment.PaymentMethod.choices)
    notes = forms.CharField(
        label="Observações",
        required=False,
        max_length=180,
        widget=forms.Textarea(attrs={"rows": 3, "placeholder": "Ex.: degradê baixo, barba alinhada..."}),
    )


class ConfirmAppointmentForm(forms.Form):
    confirm = forms.BooleanField(initial=True, widget=forms.HiddenInput)
