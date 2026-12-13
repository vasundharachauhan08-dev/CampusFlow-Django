"""
Forms: they draw the HTML inputs AND validate what the user types.
Validation messages shown on the pages come from here.
"""
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import ContactMessage, Event, User


def add_bootstrap(form):
    """Give every field the Bootstrap 'form-control' look."""
    for field in form.fields.values():
        widget = field.widget
        if isinstance(widget, forms.CheckboxInput):
            widget.attrs["class"] = "form-check-input"
        elif isinstance(widget, forms.Select):
            widget.attrs["class"] = "form-select"
        else:
            widget.attrs["class"] = "form-control"


class StudentRegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, label="First name")
    last_name = forms.CharField(max_length=50, label="Last name")
    email = forms.EmailField(label="College email")
    phone = forms.RegexField(regex=r"^\d{10}$", label="Phone number",
                             error_messages={"invalid": "Enter a 10-digit phone number."})
    department = forms.CharField(max_length=80, label="Department / branch")

    class Meta:
        model = User
        fields = ("first_name", "last_name", "username", "email", "phone", "department")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap(self)

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.STUDENT          # public sign-up can only create students
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap(self)
        self.fields["username"].widget.attrs["placeholder"] = "Username"
        self.fields["password"].widget.attrs["placeholder"] = "Password"


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ["name", "description", "category", "date", "time", "venue",
                  "image", "max_participants", "registration_deadline", "is_featured"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "date": forms.DateInput(attrs={"type": "date"}),
            "time": forms.TimeInput(attrs={"type": "time"}),
            "registration_deadline": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap(self)

    def clean_max_participants(self):
        value = self.cleaned_data["max_participants"]
        if value < 1:
            raise forms.ValidationError("Maximum participants must be at least 1.")
        return value

    def clean(self):
        cleaned = super().clean()
        event_date = cleaned.get("date")
        deadline = cleaned.get("registration_deadline")
        if event_date and deadline and deadline > event_date:
            self.add_error("registration_deadline", "Deadline cannot be after the event date.")
        return cleaned


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap(self)

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 10:
            raise forms.ValidationError("Please write at least 10 characters.")
        return message
