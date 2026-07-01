from django import forms


class URLSubmitForm(forms.Form):
    url = forms.URLField(
        label="Website URL",
        widget=forms.URLInput(
            attrs={
                "class": "form-control form-control-lg",
                "placeholder": "https://example.com",
            }
        ),
    )
