from django import forms

class PlayerSearchForm(forms.Form):
    q = forms.CharField(label="Player Name", max_length=100)