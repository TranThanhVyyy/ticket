from django import forms

from apps.accounts.models import User

from .models import Attachment, Comment, Ticket


class TicketCreateForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["title", "description", "category", "priority"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "priority": forms.Select(attrs={"class": "form-select"}),
        }


class TicketUpdateForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["title", "description", "category", "priority", "status", "assignee"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "priority": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "assignee": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["assignee"].queryset = User.objects.filter(
            role__in=[User.Role.AGENT, User.Role.MANAGER]
        )

        if user and user.role == User.Role.CUSTOMER:
            self.fields.pop("status")
            self.fields.pop("assignee")


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Nhập nội dung trao đổi...",
                }
            )
        }


class AttachmentForm(forms.ModelForm):
    ALLOWED_EXTENSIONS = {
        ".jpg",
        ".jpeg",
        ".png",
        ".gif",
        ".pdf",
        ".doc",
        ".docx",
        ".txt",
        ".xlsx",
    }
    MAX_SIZE = 5 * 1024 * 1024

    class Meta:
        model = Attachment
        fields = ["file"]
        widgets = {"file": forms.ClearableFileInput(attrs={"class": "form-control"})}

    def clean_file(self):
        uploaded = self.cleaned_data["file"]
        name = uploaded.name.lower()
        if not any(name.endswith(extension) for extension in self.ALLOWED_EXTENSIONS):
            raise forms.ValidationError("Định dạng file không hỗ trợ.")
        if uploaded.size > self.MAX_SIZE:
            raise forms.ValidationError("Dung lượng file không được vượt quá 5MB.")
        return uploaded
